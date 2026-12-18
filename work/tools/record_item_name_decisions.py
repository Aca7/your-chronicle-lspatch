"""Freeze the observed terminology and record proposals without applying them."""
import csv
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
source = root / 'work/translation/item_name_audit_2026-12-18'
out = root / 'work/translation/item_name_decisions_2026-12-18'
out.mkdir(exist_ok=True)
findings = json.loads((source/'reviewed_findings.json').read_text(encoding='utf-8'))
recommendations = json.loads((source/'recommendations.json').read_text(encoding='utf-8'))
assert len(findings['summary']) == len(recommendations) == 51
rows = []
for group, (recommended, reason) in zip(findings['summary'], recommendations):
    rows.append(dict(group=group['group'], japanese=group['ja'],
        observed_catalog_ko=group['catalog_ko'], observed_other_ko=group['other_ko'],
        category=group['category'], recommended_ko=recommended, recommendation_reason=reason,
        selected_ko='', decision_status='사용자 선택 대기', applied_status='미적용',
        applied_date='', changed_field_count='', actual_change_description='',
        audit_note=group['note']))
ledger = out/'translation_decisions.csv'
if ledger.exists():
    raise RuntimeError('Existing decision ledger is preserved; edit that ledger instead of recreating it.')
with ledger.open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
snapshots = {}
for name in ['installed_entries.json','item_name_evidence.csv','item_name_variants.csv','manifest.json','recommendations.json']:
    raw = (source/name).read_bytes()
    target = out/('baseline_'+name)
    target.write_bytes(raw)
    snapshots[target.name] = hashlib.sha256(raw).hexdigest()
(out/'baseline_hashes.json').write_text(json.dumps(snapshots, ensure_ascii=False, indent=2), encoding='utf-8')

def cell(v):
    return str(v).replace('|','\\|').replace('\n','<br>')
doc = ['# 아이템 명칭 통일 검토 및 변경 이력', '',
    '기록일: 2026-12-18. 현재 51종 모두 사용자 선택 대기·미적용 상태입니다.', '',
    '이 문서의 추천은 검토안입니다. 실제 번역 파일과 게임 파일은 수정하지 않았습니다.', '',
    '변경 전 표기와 정확한 필드 위치는 baseline_item_name_evidence.csv에 보관했습니다. 당시 설치본 전체 번역 필드는 baseline_installed_entries.json, 자산 해시는 baseline_manifest.json, 이 기록 파일들의 해시는 baseline_hashes.json에 보관했습니다.', '',
    'translation_decisions.csv의 selected_ko에 사용자 최종 선택을 기록합니다. 실제 적용 후 applied_status, applied_date, changed_field_count, actual_change_description을 채워 변경 기록을 작성합니다. 추천만 있는 항목을 적용 완료로 기록하지 않습니다.', '',
    '## 변경 전 표기와 추천안', '',
    '| 번호 | 일본어 | 변경 전 아이템명 | 변경 전 다른 표기 | 추천 | 추천 근거 |',
    '|---|---|---|---|---|---|']
for row in rows:
    doc.append('| '+' | '.join(cell(row[k]) for k in ['group','japanese','observed_catalog_ko','observed_other_ko','recommended_ko','recommendation_reason'])+' |')
doc += ['', '## 실제 적용 이력', '', '아직 적용한 변경이 없습니다.', '',
    '적용 후 기록 형식: 「일본어 [원문]에 해당하는 [기존 표기들]을 [최종 선택 표기]로 통일했습니다. [실제로 변경한 메뉴·제작법·설명 등]에 반영했습니다.」', '',
    '최종 선택에 따라 제작·판매·최대치 증가 등의 문장에 맞는 조사와 어미를 조정해야 합니다. 실제 변경 필드는 적용 후 검증 결과를 기준으로 기록합니다.', '']
(out/'변경이력_검토대장.md').write_text('\n'.join(doc), encoding='utf-8')
print(f'Recorded {len(rows)} proposals; selected=0; applied=0; baseline snapshots={len(snapshots)}')
