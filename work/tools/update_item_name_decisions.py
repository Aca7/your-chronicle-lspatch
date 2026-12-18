"""Record the user's final terminology choices; do not patch translations."""
import csv
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
out = root / 'work/translation/item_name_decisions_2026-12-18'
path = out / 'translation_decisions.csv'
with path.open(encoding='utf-8-sig', newline='') as f:
    reader = csv.DictReader(f)
    columns = list(reader.fieldnames)
    rows = list(reader)
entries = json.loads((out/'baseline_installed_entries.json').read_text(encoding='utf-8'))

# Explicit user exceptions override the previously recorded recommendation.
overrides = {
    '謎肉': '수상한 고기',
    '焼肉フェスティバル': '고기 파티',
    'ダブルスモークフィッシュ': '재벌 훈제 생선',
    '岩石シチュー': '암석 스튜',
    '岩石キャンディー': '암석 캔디',
    'ブロンズチェスト': '동 상자',
    'シルバーチェスト': '은 상자',
    '神の嘆き': '신의 비탄',
    'デザートカーニバル': '디저트 파티',
    'ゴールドチェスト': '금 상자',
}
additional = [
    ('ITEM-52', 'デザートカーニバル', '[Translation]Resource_Name', 'dessertCarnival',
     '기존 51종은 혼용 검사 대상이었으며, 이 항목은 사용자가 별도로 명칭 변경을 선택하셨습니다.'),
    ('ITEM-53', 'ゴールドチェスト', '[Translation]Permanent_Resource_Name', 'goldChest',
     '일본어 골드 상자 항목의 존재를 확인했습니다. 사용자가 동·은·금 상자 체계로 선택하셨습니다.'),
]
for ident, ja, table, item_id, note in additional:
    if any(r['japanese'] == ja for r in rows):
        continue
    base = next(e for e in entries if e['table'] == table and e['id'] == item_id and e['field'] == 'name')
    assert base['ja'] == ja
    values = sorted({e['ko'] for e in entries if e['ja'] == ja and e['ko'] != base['ko']})
    row = dict.fromkeys(columns, '')
    row.update(group=ident, japanese=ja, observed_catalog_ko=base['ko'],
        observed_other_ko=' / '.join(values), category='사용자 추가 선택',
        recommended_ko='', recommendation_reason='사용자가 직접 선택하신 추가 항목입니다.',
        applied_status='미적용', audit_note=note)
    rows.append(row)

for name in ('decision_basis', 'decision_date'):
    if name not in columns:
        columns.append(name)
for row in rows:
    assert row['applied_status'] == '미적용', 'Applied history must not be overwritten.'
    row['selected_ko'] = overrides.get(row['japanese'], row['recommended_ko'])
    assert row['selected_ko']
    row['decision_status'] = '사용자 확정'
    row['decision_date'] = '2026-12-18'
    row['decision_basis'] = ('사용자 직접 지정' if row['japanese'] in overrides
        else '나머지는 추천안대로 진행한다는 사용자 선택')
assert len(rows) == 53 and len({r['japanese'] for r in rows}) == 53
with path.open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)

event = dict(date='2026-12-18', original_audit_groups=51, additional_groups=2,
    decision='명시한 예외를 제외한 나머지는 추천안으로 사용자 확정',
    explicit_choices=overrides,
    followup_answer='고기 파티',
    applied_to_translation_sources=False, applied_to_game=False,
    approved_names={r['japanese']: r['selected_ko'] for r in rows})
(out/'user_confirmed_names.json').write_text(json.dumps(event, ensure_ascii=False, indent=2), encoding='utf-8')
with (out/'approved_item_names.csv').open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['group', 'ja', 'ko', 'decision_basis'])
    writer.writeheader()
    writer.writerows(dict(group=r['group'], ja=r['japanese'], ko=r['selected_ko'], decision_basis=r['decision_basis']) for r in rows)

def cell(v):
    return str(v).replace('|', '\\|').replace('\n', '<br>')

doc = ['# 아이템 명칭 통일 검토 및 변경 이력', '',
    '최종 선택 기록일: 2026-12-18. 기존 혼용 검사 51종과 사용자 추가 선택 2종, 총 53종의 표기를 확정했습니다.', '',
    '**확정 53종 / 번역 원장 적용 0종 / 게임 적용 0종**입니다. 실제 변경 이력은 아직 없습니다.', '',
    '사용자가 명시한 예외와 후속 답변을 우선하고, 나머지 항목은 앞서 제안한 추천안으로 확정했습니다. 고기 파티는 유지하며 디저트 카니발은 디저트 파티로 선택하셨습니다. 생선 이름은 사용자 입력 그대로 재벌 훈제 생선입니다.', '',
    '## 원문 확인', '',
    '- 고기 파티: 焼肉フェスティバル. 뜻은 고기구이 페스티벌입니다.',
    '- 디저트 카니발: デザートカーニバル. 뜻은 디저트 카니발입니다. 확정 표기는 디저트 파티입니다.',
    '- 상자: ブロンズチェスト / シルバーチェスト / ゴールドチェスト 항목이 모두 존재합니다. 사용자가 선택하신 한국어 표기는 동 상자 / 은 상자 / 금 상자입니다.', '',
    '## 확정 대장', '',
    '| 번호 | 일본어 | 변경 전 아이템명 | 변경 전 다른 표기 | 이전 추천안 | 사용자 확정 | 결정 근거 | 적용 |',
    '|---|---|---|---|---|---|---|---|']
for row in rows:
    doc.append('| ' + ' | '.join(cell(row[k]) for k in ['group','japanese','observed_catalog_ko','observed_other_ko','recommended_ko','selected_ko','decision_basis','applied_status']) + ' |')
doc += ['', '## 추천 근거 및 검사 메모', '',
    '| 번호 | 추천 당시 근거 | 검사 메모 |', '|---|---|---|']
for row in rows:
    doc.append('| ' + ' | '.join(cell(row[k]) for k in ['group','recommendation_reason','audit_note']) + ' |')
doc += ['', '## 변경 전 기록 보관', '',
    '변경 전 표기와 정확한 필드 위치는 baseline_item_name_evidence.csv에 보관했습니다. 당시 설치본 전체 번역 필드는 baseline_installed_entries.json에 있으므로 추가 선택한 디저트·금 상자의 원문과 기존 표기도 확인할 수 있습니다. 자산 해시는 baseline_manifest.json, 이 기준 기록 파일들의 해시는 baseline_hashes.json에 보관했습니다. 이 파일들은 이번 선택 기록 과정에서 변경하지 않았습니다.', '',
    'translation_decisions.csv는 사용자 확정 표기 및 적용 상태를 보관하는 대장입니다. approved_item_names.csv와 user_confirmed_names.json은 확정 표기를 조회하기 위한 목록입니다.', '',
    '## 실제 적용 이력', '', '아직 적용한 변경이 없습니다.', '',
    '실제 적용 후 translation_decisions.csv의 applied_status, applied_date, changed_field_count, actual_change_description을 채워 기록합니다. 유지하기로 한 이름의 기본 아이템명은 변경하지 않더라도 다른 메뉴의 혼용을 통일한 경우 실제로 바꾼 필드만 집계합니다.', '',
    '적용 후 기록 형식: 「일본어 [원문]에 해당하는 [기존 표기들]을 [사용자 확정 표기]로 통일했습니다. [실제로 변경한 메뉴·제작법·설명 등]에 반영했습니다.」', '',
    '제작·판매·최대치 증가 등의 문장에 맞는 조사와 어미는 실제 적용할 때 조정하며, 실제 변경 위치를 검증한 후 변경 이력을 확정합니다.', '']
(out/'변경이력_검토대장.md').write_text('\n'.join(doc), encoding='utf-8')

# Verify that recording a decision did not change its baseline or game assets.
for name, expected in json.loads((out/'baseline_hashes.json').read_text(encoding='utf-8')).items():
    assert hashlib.sha256((out/name).read_bytes()).hexdigest() == expected
manifest = json.loads((out/'baseline_manifest.json').read_text(encoding='utf-8'))
for name, expected in manifest['source_sha256'].items():
    assert hashlib.sha256((root.parent/'YourChronicle_Data'/name).read_bytes()).hexdigest() == expected
print('PASS: 53 user-confirmed names recorded; 0 applied; baseline and game asset hashes unchanged.')
