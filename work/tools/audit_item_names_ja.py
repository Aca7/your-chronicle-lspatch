"""Read installed item terminology; write review artifacts only."""
import hashlib
import json
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pydeps'))
sys.path.insert(0, str(ROOT / 'repatcher'))
from patch_pc_textassets import load_tables, language_groups, identity_header, row_value
from unity_io import close_environment

data = ROOT.parent / 'YourChronicle_Data'
out = ROOT / 'work/translation/item_name_audit_2026-12-18'
out.mkdir(exist_ok=True)
assets = ('resources.assets', 'sharedassets0.assets', 'sharedassets1.assets')
before = {n: hashlib.sha256((data/n).read_bytes()).hexdigest() for n in assets}
manifest_path = out/'manifest.json'
if manifest_path.exists():
    original = json.loads(manifest_path.read_text(encoding='utf-8'))
    if original['source_sha256'] != before:
        raise RuntimeError('The installed assets differ from this dated audit. Preserve the original audit and use a new output directory for a new audit.')
tables, envs = load_tables(data)
entries = []
for name, table in sorted(tables.items()):
    headers = table.rows[0]
    groups, _ = language_groups(headers)
    for number, row in enumerate(table.rows[1:], 2):
        ident = row_value(row, headers, identity_header(headers))
        for field, group in groups.items():
            entries.append(dict(table=name, row=number, id=ident, field=field,
                ja=row_value(row, headers, group.get('ja')),
                ko=row_value(row, headers, group.get('zh')),
                en=row_value(row, headers, group.get('en'))))
for env in envs.values():
    close_environment(env)
after = {n: hashlib.sha256((data/n).read_bytes()).hexdigest() for n in assets}
assert before == after
(out/'installed_entries.json').write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding='utf-8')
(out/'manifest.json').write_text(json.dumps(dict(tables=len(tables), fields=len(entries),
    japanese_fields=sum(bool(e['ja'].strip()) for e in entries),
    source_sha256=before, unchanged=before == after), ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(dict(tables=len(tables), fields=len(entries), output=str(out)), ensure_ascii=False))

# Short ordinary words require manual review; exact substring matches are only
# candidate generation. Longer catalog names take precedence over nested ones.
catalog_tables = {'[Translation]Resource_Name', '[Translation]Equipment_Name',
    '[Translation]2ndEquipment_Name', 'UniqueEquipmentNameList',
    '[Translation]Permanent_Resource_Name'}
items = [e for e in entries if e['table'] in catalog_tables and
    e['field'].lower() == 'name' and len(e['ja']) >= 2 and e['ko'] and e['ja'] != '？？？']
norm = lambda s: re.sub(r'\s+', '', s)
candidates = []
for item in items:
    refs = []
    for entry in entries:
        if entry is item or item['ja'] not in entry['ja'] or norm(item['ko']) in norm(entry['ko']):
            continue
        if any(len(b['ja']) > len(item['ja']) and item['ja'] in b['ja'] and b['ja'] in entry['ja'] for b in items):
            continue
        refs.append(entry)
    if refs:
        candidates.append(dict(item=item, refs=refs))
(out/'candidates.json').write_text(json.dumps(candidates, ensure_ascii=False, indent=2), encoding='utf-8')
reviewed = json.loads((out/'reviewed_groups.json').read_text(encoding='utf-8'))
summary, evidence = [], []
for number, (key, category, variants, note) in enumerate(reviewed, 1):
    if key == 'stone':
        item = next(e for e in entries if e['table'] == '[Translation]Resource_Name' and e['id'] == key and e['field'] == 'name')
        refs = [e for e in entries if e['table'] == '[Translation]Instant_Action_Name' and e['id'] == key and e['field'] == 'name']
    else:
        candidate = candidates[key]
        item, refs = candidate['item'], candidate['refs']
    if key == 39:
        refs = [e for e in refs if e['table'] != 'backers']
    if key == 45:
        refs = [e for e in refs if e['table'] == '[Translation]Quest_ProgressEffect']
    if key == 32:
        refs = refs + [e for e in entries if e['id'] == 'donateTheWoodenStatue' and e['field'] == 'name']
    assert refs, key
    group_id = f'ITEM-{number:02}'
    summary.append(dict(group=group_id, category=category, ja=item['ja'], catalog_ko=item['ko'], other_ko=variants, note=note))
    for role, entry in [('아이템 목록', item), *[('다른 표기 위치', e) for e in refs]]:
        evidence.append(dict(group=group_id, role=role, **entry))

def write_csv(name, rows):
    with (out/name).open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
write_csv('item_name_variants.csv', summary)
write_csv('item_name_evidence.csv', evidence)
(out/'reviewed_findings.json').write_text(json.dumps(dict(summary=summary, evidence=evidence), ensure_ascii=False, indent=2), encoding='utf-8')

def cell(value):
    return str(value).replace('|', '\\|').replace('\r', '').replace('\n', '<br>')

report = ['# 일본어 기준 아이템 이름 혼용 검사', '',
    '검사일: 2026-12-18. 현재 설치된 YourChronicle_Data를 직접 읽었습니다.', '',
    f'- 검사 범위: 번역표 {len(tables)}개, 언어 필드 {len(entries):,}개. 자원·음식·장비·소모품 이름을 관련 메뉴·제작법·퀘스트·설명·도움말·대사와 대조했습니다.',
    f'- 확인한 표기 차이: {len(summary)}종. 모두 오류라는 뜻은 아니며, 의미가 같은 축약·표기 차이를 별도 구분했습니다.',
    '- 일본어 아이템명과 관련 일본어 문맥을 기준으로 판별했습니다. 영어는 동일 아이템을 확정하는 기준으로 사용하지 않았습니다.',
    '- 과거 번역 원장과 현행 게임 결과를 합산하지 않았습니다. 원문에서 다른 아이템인 臭い袋와 超・臭い袋도 별도 항목입니다.',
    '- 띄어쓰기만 다른 경우, 일반 문장에서의 목재/나무·생선/물고기 같은 자연스러운 표현, 아이템명 생략만 있는 설명, 후원자 고유 장비와의 단어 중복은 제외했습니다.',
    '- 일본어 한 글자 일반어 및 축약형은 별도 확인했습니다. 木の像/木像는 기부 행동의 문맥을 확인하여 묶었습니다.',
    '- 게임 및 패치기, 번역 원장에는 수정하지 않았습니다. 자산 3개의 검사 전후 SHA-256이 동일합니다.',
    '- 목록의 한국어 열은 관찰한 현행 표기이며, 통일 권장안이나 승인된 새 번역이 아닙니다.', '',
    '요약 CSV: item_name_variants.csv / 정확한 일본어·한국어와 위치: item_name_evidence.csv', '']
for category in dict.fromkeys(r['category'] for r in summary):
    rows = [r for r in summary if r['category'] == category]
    report += [f'## {category} ({len(rows)}종)', '',
        '| 번호 | 일본어 아이템명 | 아이템 목록 표기 | 다른 곳의 표기 | 위치·판정 메모 |',
        '|---|---|---|---|---|']
    for r in rows:
        report.append('| ' + ' | '.join(cell(r[k]) for k in ('group','ja','catalog_ko','other_ko','note')) + ' |')
    report.append('')
report += ['## 원문과 위치 근거', '', 'row는 추출한 번역표의 CSV 레코드 번호이며 헤더를 1로 셉니다. 원문 줄바꿈은 보존했습니다.', '']
for r in summary:
    report += [f"### {r['group']} — {r['ja']}", '', '| 역할 | 번역표 | ID | 필드 | row | 일본어 | 한국어 |', '|---|---|---|---|---|---|---|']
    for e in evidence:
        if e['group'] == r['group']:
            report.append('| ' + ' | '.join(cell(e[k]) for k in ('role','table','id','field','row','ja','ko')) + ' |')
    report.append('')
(out/'item_name_audit.md').write_text('\n'.join(report), encoding='utf-8')
print(json.dumps(dict(reviewed_groups=len(summary), evidence_rows=len(evidence),
    categories={c:sum(r['category']==c for r in summary) for c in dict.fromkeys(r['category'] for r in summary)}), ensure_ascii=False))
