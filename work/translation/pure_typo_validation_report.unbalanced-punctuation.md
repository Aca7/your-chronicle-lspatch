# unbalanced-punctuation 2차 검증 보고서

검증 대상: `work/translation/pure_typo_candidates.csv` 중 `kind = unbalanced-punctuation` 28건
대조 파일: `work/translation/translation_workbook.apply-ko.corrected.csv`

## verdict 통계

| verdict | count |
|---|---:|
| confirmed-typo | 0 |
| valid-expression | 13 |
| context-review | 15 |

## 확정 오타 목록

확정 오타로 판정한 항목은 없습니다.

## 검토 메모

- `valid-expression`은 이모티콘, 예시 표기, 섹션 라벨, 수식 서식처럼 의도된 표기로 보이는 항목들이다.
- `context-review`는 수식/잠금용 기호열처럼 한국어 오타만으로 판정하기 어려워 원본 정의 확인이 필요한 항목들이다.
- 원본 workbook과 교정본 workbook은 수정하지 않았다.

## 파일

- validated CSV: `pure_typo_candidates.validated.unbalanced-punctuation.csv`
- report: `pure_typo_validation_report.unbalanced-punctuation.md`
