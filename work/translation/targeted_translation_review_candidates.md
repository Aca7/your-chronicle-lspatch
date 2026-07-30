# Your Chronicle 2차 번역 검증 후보

이 파일은 후보 추출 결과이며 번역 원본이나 APK를 수정하지 않았다.

## 데이터 품질 점검

- 워크북 행 수: 15,050
- 1차 검증 결과 파일 수: 205
- 1차 검증 완료 행: 10,073
- 1차 결과 중복 레코드: 18건, 판정 불일치 0건
- 워크북과 식별자가 맞지 않아 제외한 1차 결과: 159건
- 1차 결과의 source_file만 입력 배치와 달랐던 행: 162건
- 미검증 행: 4,977
- 1차 비정상 판정 후보: 876 — {'translation-issue': 288, 'context-review': 135, 'confirmed-typo': 100, 'term-conflict': 353}
- 미검증 행에서 heuristic으로 추가된 후보: 1,369건(중복 사유 포함)
- 최종 고유 후보 행: 2,038
- 후보 범위: {'first-pass-finding': 876, 'remaining-heuristic': 1162}
- 위험도 분포: {'3': 697, '2': 1165, '1': 176} (3=높음, 2=중간, 1=낮음)

## 후보 선정 기준

- 1차 검증에서 valid가 아닌 모든 행을 보존했다.
- 남은 행에서는 명백한 반복·혼합 문자·빈 번역·플레이스홀더 불일치·동일 원문 용어 충돌을 우선 추렸다.
- 휴리스틱은 오탐 가능성이 있으므로 자동 수정하지 않는다.
- 동일 후보에 여러 사유가 있으면 한 행에 사유 코드를 합쳤다.

## 산출물

- 후보 CSV: `/Users/gilsek/Documents/Codex/2026-07-28/apk-lspatch/work/translation/targeted_translation_review_candidates.csv`
- 이 보고서: `/Users/gilsek/Documents/Codex/2026-07-28/apk-lspatch/work/translation/targeted_translation_review_candidates.md`
