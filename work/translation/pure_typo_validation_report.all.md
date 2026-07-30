# 유어 크로니클 오타 후보 전체 검증 보고

오타 후보 생성기의 종류별 행을 에이전트 검증 결과로 합쳤다. `rare-repeated-token`은 반복 음절/반복 어절 후보의 부분집합이므로 해당 검증 결과를 재사용했다.

- 원시 후보 행: 964
- 검증 결과 행: 964
- confirmed-typo: 0
- valid-expression: 949
- context-review: 15

이번 자동 후보군에서는 추가 확정 오타가 발견되지 않았다. 이는 번역 전체가 오타 없음이라는 뜻이 아니라, 후보 생성 규칙으로 포착된 범위의 판정 결과다.

세부 결과: `pure_typo_candidates.validated.all.csv`
