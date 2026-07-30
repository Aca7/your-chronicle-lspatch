# 전체 용어 사전 커버리지 보고서

## 생성 범위

- 원본 workbook: `translation_workbook.apply-ko.csv` (15,050행)
- 이름·라벨 inventory: 8,067행
- 단어가 아닌 UI 토큰 별도 보관: `fantasy_glossary.nonlexical-ui.csv` (48행)
- 고유 영문+field 항목: 6,170개
- 기존 curated draft와 직접 연결된 항목: 64개
- 별도 충돌 검토 목록: `fantasy_glossary.conflict-review.csv` (344개)
- 설명문 전체는 문장 번역 영역이므로 이 inventory에서 제외하고, 이름·라벨의 용어 일관성에 집중했다.

## 상태별 분류

- `stable-candidate`: 5,762개 — 현재 한글 변형이 하나인 항목
- `conflict-review`: 344개 — 같은 영문+field에 한글 변형이 둘 이상인 항목
- `curated-draft`: 64개 — 사람이 작성한 판타지 사전 후보와 연결된 항목
- 혼합 문자 경고: 166개 — 정상적인 HP/EXP/DLC 같은 표기는 별도 판정 필요

## 해석

이 파일은 모든 항목을 잃지 않고 모아 둔 번역 메모리다. `canonical_ko_candidate`는 확정 번역이 아니라, curated 사전이 있으면 그 값을 우선하고 없으면 현재 가장 많이 쓰인 한글을 임시 후보로 넣은 값이다.

구성 단어 빈도 후보는 1,663개이며, 이 목록을 사용해 전체 문구에서 같은 단어의 변형을 추가 검토할 수 있다.

## 다음 적용 기준

1. `fantasy_glossary.draft.csv`의 승인 항목을 먼저 확정한다.
2. 이 파일의 `conflict-review`를 원문·field·key 문맥으로 검토한다.
3. 확정된 항목만 translation workbook에 매핑한다.
4. 적용 후 같은 검사를 반복해 신규 충돌과 혼합 문자를 확인한다.

이번 생성 작업은 번역 workbook과 APK를 수정하지 않았다.
