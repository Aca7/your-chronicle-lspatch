# 반복음절 후보 2차 검증 보고서

## 요약

- 대상: `pure_typo_candidates.csv` 중 `kind=repeated-syllable`
- 검토 건수: 629건
- 판정 결과: confirmed-typo 0건, valid-expression 629건, context-review 0건
- 보정본 비교: 후보 `ko`와 `translation_workbook.apply-ko.corrected.csv`의 `ko`는 전체적으로 일치했으며, 이번 검증에서는 확정 오타를 찾지 못했습니다.

## 판정 기준

- valid-expression: 표준적인 의태어·감탄사·중첩 표현, 조사/어미 결합으로 생긴 자연스러운 반복, 고유명사·음역·서술상 자연스러운 반복
- confirmed-typo: 명백한 철자/문자 혼입/중복 오타
- context-review: 오타가 아니라 번역 개선, 용어 통일, 문맥 판단이 필요한 경우

## 판정 결과

- valid-expression: 629건
- context-review: 0건
- confirmed-typo: 0건

## 확정 오타 목록

없음.

## 메모

이번 kind는 대부분이 한국어에서 정상적으로 쓰이는 반복/중첩 형태였다. 예를 들어 조사 결합(`마을을`, `무언가가`, `기기에`), 활용형(`사라지지`, `다가가지`, `채워지지`), 고유표기(`노노모`), 그리고 의태어/감탄사(`하하하`, `오오`, `으아아앙`)가 중심이었다. 문맥을 함께 대조했을 때도 별도의 교정이 필요한 명백한 반복 오타는 확인되지 않았다.
