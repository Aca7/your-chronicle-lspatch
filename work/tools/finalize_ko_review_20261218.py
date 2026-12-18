"""Record verified installation results and the actual before/after history."""
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'work/translation/untranslated_2026-12-18'
DECISIONS=ROOT/'work/translation/item_name_decisions_2026-12-18'
verification=json.loads((OUT/'verification.json').read_text(encoding='utf-8'))
installed_hashes={}
for name,before in verification['source_hashes'].items():
    actual=hashlib.sha256((ROOT.parent/'YourChronicle_Data'/name).read_bytes()).hexdigest()
    assert actual==verification['output_hashes'].get(name,before),name
    installed_hashes[name]=actual
assert '교체할 파일 0개' in (OUT/'reapply.txt').read_text(encoding='utf-8-sig')
with (ROOT/'work/translation/current_ko_review.csv').open(encoding='utf-8-sig',newline='') as f:
    changes=list(csv.DictReader(f))
by_group=defaultdict(set)
for change in changes:
    for group in change['groups'].split('|'):
        if group:by_group[group].add((change['table'],change['row'],change['field']))
by_group['ITEM-32'].update([('static','sharedassets1.assets','HardmodeExplanation'),('static','level1','HardmodeExplanation')])
with (DECISIONS/'translation_decisions.csv').open(encoding='utf-8-sig',newline='') as f:
    reader=csv.DictReader(f);columns=reader.fieldnames;choices=list(reader)
for row in choices:
    count=len(by_group[row['group']]);assert count>0,row['group']
    old=set([row['observed_catalog_ko'],*row['observed_other_ko'].split(' / ')])-{row['selected_ko'],''}
    row.update(applied_status='게임·패치기 적용 완료',applied_date='2026-12-18',changed_field_count=str(count),
        actual_change_description=' / '.join(sorted(old))+' 표기를 '+row['selected_ko']+'로 통일했습니다. 실제 변경 위치는 current_ko_review.csv 및 static_repairs_review.csv에 기록했습니다.')
with (DECISIONS/'translation_decisions.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=columns);writer.writeheader();writer.writerows(choices)
event=json.loads((DECISIONS/'user_confirmed_names.json').read_text(encoding='utf-8'))
event.update(applied_to_translation_sources=True,applied_to_game=True,applied_date='2026-12-18',patcher_version='0.2.6')
(DECISIONS/'user_confirmed_names.json').write_text(json.dumps(event,ensure_ascii=False,indent=2),encoding='utf-8')

def cell(value):
    return str(value).replace('|','\\|').replace('\n','<br>')

doc=['# 아이템 명칭 통일 검토 및 변경 이력','',
    '2026-12-18: 사용자 확정 53종을 번역 원장·용어집·패치기 v0.2.6 및 설치된 게임에 반영했습니다. 명칭 통일은 번역표 157필드와 고정 UI 2곳이며, 별도로 미번역·누락 번역 8필드와 Unlock 고정 UI 2곳을 수정했습니다. 합계는 번역표 165필드와 고정 UI 4곳입니다.','',
    '고기 파티·수상한 고기·신의 비탄은 기본 아이템명을 유지하면서 다른 곳의 혼용을 통일했습니다. 디저트 파티, 재벌 훈제 생선, 암석 스튜·암석 캔디, 동·은·금 상자는 사용자가 직접 선택하신 표기로 적용했습니다.','',
    '## 변경 전·후','',
    '| 번호 | 일본어 | 이전 아이템명 | 이전 다른 표기 | 최종 표기 | 변경 위치 수 |',
    '|---|---|---|---|---|---|']
for row in choices:
    doc.append('| '+' | '.join(cell(row[k]) for k in ['group','japanese','observed_catalog_ko','observed_other_ko','selected_ko','changed_field_count'])+' |')
doc += ['', '## 실제 변경 위치와 검증','',
    '- 번역표의 정확한 일본어·영어 매칭 원문, ID, 필드, 변경 전·후: [current_ko_review.csv](../current_ko_review.csv)',
    '- 고정 UI 변경 전·후: [static_repairs_review.csv](../untranslated_2026-12-18/static_repairs_review.csv)',
    '- 적용 및 재적용 보고: [apply.txt](../untranslated_2026-12-18/apply.txt), [reapply.txt](../untranslated_2026-12-18/reapply.txt)',
    '- 독립 검증: [verification.json](../untranslated_2026-12-18/verification.json)',
    '- 당시 설치본 전체 번역 원문과 기존 표기는 baseline_installed_entries.json에 보존했습니다. 기준 파일 해시는 baseline_hashes.json에 있습니다.',
    '- 변경 위치 수는 각 아이템이 반영된 필드 수입니다. 한 필드에 여러 아이템이 있으면 각 아이템에 집계되므로 이 열의 합계는 전체 변경 필드 수와 다를 수 있습니다.','',
    '일본어·영어 원문, 숫자·변수·태그, 비대상 객체, UI 문자열 외 스타일 바이트를 보존했습니다. 설치 파일이 검증한 출력본의 해시와 일치하며, 다시 적용하면 변경 0개입니다. 게임 실행 화면의 육안 검사는 수행하지 않았습니다.','']
(DECISIONS/'변경이력_검토대장.md').write_text('\n'.join(doc),encoding='utf-8')

classification=[]
for e in json.loads((OUT/'candidates.json').read_text(encoding='utf-8')):
    if any(e['table']==c['table'] and e['id']==c['id'] and e['field']==c['field'] and e['ja']==c['ja'] for c in changes):
        status='번역 완료'
    elif e['table']=='yc_version_list':status='후원자 고유명 보존'
    elif any('가'<=c<='힣' for c in e['ko']):status='이미 한국어 번역됨: 일본어식 목록 기호를 오탐한 후보'
    elif e['id']=='ePoint_unused3':status='앞 문장의 한국어 어순에 맞춘 문장 종결 부호'
    else:status='능력치 약어·변수·말줄임표·의도적인 잠금 기호 보존'
    classification.append({**e,'status':status})
(OUT/'untranslated_review.json').write_text(json.dumps(classification,ensure_ascii=False,indent=2),encoding='utf-8')

summary=['# 2026-12-18 한국어 번역 보완 및 명칭 통일','',
    '패치기 버전: v0.2.6. 설치된 게임에서 적용 및 재적용 무변경 검증을 완료했습니다.','',
    '## 변경 사항','',
    '- 미번역 5필드를 번역했습니다: 2.8.3·2.8.4 패치 이력, 원죄 상한 일괄 처치 옵션 설명, 소녀의 방 확인 문구, 가려진 이름과 대화하는 행동명.',
    '- 누락 번역 3필드를 보완했습니다: 오프라인 보너스의 감소·가산·곱연산 설명과 계산 예시, 현재 및 이전 단축키 슬롯 설명.',
    '- 사용자 확정 아이템 이름 53종을 관련 메뉴·제작법·판매·퀘스트·설명·대사에서 통일했습니다. 명칭 관련 번역표 변경은 157필드입니다.',
    '- Unlock 고정 UI 2곳을 해금으로 번역하고, 고정된 보상 설명 2곳의 청동 상자를 동 상자로 변경했습니다.',
    '- 전체 변경은 번역표 165필드와 고정 UI 4곳이며 설치 파일 4개를 교체했습니다.',
    '- 과거 번역 원장은 일치하는 한국어 160필드만 수정했습니다. 현재 버전에만 있거나 원문이 바뀐 5필드는 별도 원문 매칭 CSV로 패치기에 내장했습니다.',
    '- 기존 클라이언트의 줄바꿈 형식만 다른 번역은 불필요하게 덮어쓰지 않도록 했습니다.','',
    '## 사용자 확정 예외','',
    '수상한 고기 / 고기 파티 / 디저트 파티 / 재벌 훈제 생선 / 암석 스튜 / 암석 캔디 / 동 상자 / 은 상자 / 금 상자 / 신의 비탄을 사용합니다. 나머지는 승인된 추천안입니다.','',
    '## 원문 대조와 검사 범위','',
    '현재 설치본의 번역표 74개, 언어 필드 15,614개와 실제 TextMeshProUGUI 고정 문자열 2,254개를 검사했습니다. 2.8.4 패치 이력은 [공식 일본어 공지](https://steamcommunity.com/app/1546320/announcements/?l=japanese)와 대조했습니다. 영어와 일본어의 이력 항목 수가 달라 일본어에 없는 항목을 임의로 추가하지 않았습니다.',
    '후원자 이름, 게임·플랫폼 이름, 입력 키·능력치 약어, 언어 선택의 자국어 표기, 잠금 상태의 기호는 번역 누락과 구분했습니다. 기존 New 표식은 현행 프로젝트의 명시된 표시 규칙을 유지했습니다. 오프라인 도움말의 계산값은 일본어에 있는 그대로 보존했습니다.','',
    '## 검증 결과','',
    '- 현재 설치본에 대한 패치기 자체 검사와 별도 출력 적용을 통과했습니다.',
    '- 독립 UnityPy 검사에서 일본어·영어 및 비번역 열, 원문 숫자·변수·태그, 비대상 객체 바이트, UI 문자열 외 스타일 바이트 보존을 확인했습니다.',
    '- 53종의 확정 이름이 실제 해당 아이템명 필드에 일치합니다.',
    '- 모의 마이너 업데이트 검사에서 새 행·객체·의존성 보존, 미지원 UI·표 건너뛰기, 비호환 폰트의 출력 전 거부를 확인했습니다.',
    '- 실제 설치 후 검증 출력본 해시 일치를 확인했고 재적용 결과는 번역·UI·파일 변경 모두 0개입니다.',
    '- 게임 실행 화면의 육안 검사는 수행하지 않았습니다.','',
    '## 상세 기록','',
    '- [아이템 변경 전·후 대장](../work/translation/item_name_decisions_2026-12-18/변경이력_검토대장.md)',
    '- [번역표 실제 변경 165필드](../work/translation/current_ko_review.csv)',
    '- [고정 UI 변경 4곳](../work/translation/untranslated_2026-12-18/static_repairs_review.csv)',
    '- [번역 원장 변경 160필드](../work/translation/untranslated_2026-12-18/workbook_changes.csv)',
    '- [독립 검증 결과](../work/translation/untranslated_2026-12-18/verification.json)',
    '- [미번역 후보 판정](../work/translation/untranslated_2026-12-18/untranslated_review.json)','']
(ROOT/'docs/TRANSLATION_UPDATE_2026-12-18.md').write_text('\n'.join(summary),encoding='utf-8')
installation=dict(applied=True,date='2026-12-18',translation_fields=165,static_fields=4,
    installed_sha256=installed_hashes,patcher_sha256=hashlib.sha256((ROOT.parent/'한국어패치기.exe').read_bytes()).hexdigest(),
    reapply_changed_files=0,patcher_version='0.2.6')
(OUT/'installation.json').write_text(json.dumps(installation,ensure_ascii=False,indent=2),encoding='utf-8')
print('Recorded installed changes: 53 item decisions, 165 translation fields, 4 UI labels; 0 changes on repeat application.')
