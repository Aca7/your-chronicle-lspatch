# 유어 크로니클 오타 후보 2차 검증 보고서

> 이번 차수는 사용자 요청에 따라 `mixed-token`, `duplicate-word`, `repeated-pair`만 개별 검증했다.
> 나머지 후보는 수정하지 않고 `context-review`로 일괄 보류했다.

## 판정 통계

- 후보 입력: 945행
- 원문 workbook 대조: 15,050행
- 개별 검증 대상: 165행
- 일괄 보류 대상: 780행
- `confirmed-typo`: 0행
- `valid-expression`: 165행
- `context-review`: 780행

### 유형별 판정

| 후보 kind | confirmed-typo | valid-expression | context-review |
|---|---:|---:|---:|
| `duplicate-word` | 0 | 8 | 0 |
| `mixed-token` | 0 | 99 | 0 |
| `rare-repeated-token` | 0 | 0 | 128 |
| `repeated-pair` | 0 | 58 | 0 |
| `repeated-syllable` | 0 | 0 | 624 |
| `unbalanced-punctuation` | 0 | 0 | 28 |

## 확정 오타

이번에 개별 검증한 세 유형에서는 원문 대조상 단순 오타로 확정할 항목이 없었다. 따라서 `corrected_ko`는 모두 비워 두었다.

## 정상 표현 예시

- `하하하하`, `오오`, `이봐 이봐`, `그래 그래`: 원문 대화체의 감탄·반복을 보존한 표현
- `꼬깃꼬깃한`, `너덜너덜한`, `차례차례`, `말랑말랑한`: 정상적인 의태어·반복 어휘
- `Chronicle을`, `Steam의`, `DLC를`, `HP를`, `AHA가`: 고유명·플랫폼명·기능 약어와 한국어 조사의 결합
- 태그·스프라이트·키보드 표기·수식·잠금용 기호: 게임 데이터 형식으로 보존

## 문맥 검토 기준

- 반복 음절이 단어 내부에 있어도 사전어·의태어·감탄사이면 오타로 확정하지 않는다.
- 표기 개선, 용어 통일, 어색한 번역, 띄어쓰기 개선은 순수 오타와 분리해 `context-review`로 둔다.
- 외국어 고유명·약어·플랫폼명은 문자 혼입만으로 오타 처리하지 않는다.
- 현재 범위 밖 후보는 개별 원문 판정을 하지 않았으므로 후속 검토가 필요하다.

## 산출물 및 변경 제한

- 검증 결과: `pure_typo_candidates.validated.csv`
- 이 보고서: `pure_typo_validation_report.md`
- 후보 원본과 번역 workbook은 읽기만 했으며 수정하지 않았다.
