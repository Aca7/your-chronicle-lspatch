# strict 번역 검증 결과 노트

## 범위와 원칙

- 후보 전체: 2,038행
- 결과 파일: 21개 (pilot 1개 + strict 배치 20개)
- 결과가 매핑된 후보: 2,038행
- 미검증 후보: 0행
- 전체 문장 재번역은 하지 않았으며, strict 판정과 짧은 근거만 기록했다.
- 이 단계에서는 워크북·APK에 어떤 수정도 적용하지 않았다.

## 판정 집계

- `valid`: 1,226행
- `confirmed-typo`: 120행
- `translation-issue`: 327행
- `term-conflict`: 226행
- `context-review`: 139행
- `unreviewed`: 0행

## 후속 조치별 분류

- `no-action`: 1,230행
- `terminology-context-review`: 365행
- `translation-manual-review`: 327행
- `typo-correction-candidate`: 88행
- `typo-proposal-needs-reconstruction`: 28행

## 확인 결과

- 오타 판정 후보: 120행. 이 목록은 [strict_translation_typo_candidates.csv](strict_translation_typo_candidates.csv)에서 확인한다.
- 전체 행 교정본으로 보이는 오타 후보: 88행.
- 단어 조각 또는 불완전한 교정안: 28행. 원문 행에 직접 조합하기 전 수동 확인이 필요하다.
- 번역 오류·용어 충돌·문맥 재검토 후보: 688행. 수정 전에는 [strict_translation_action_candidates.csv](strict_translation_action_candidates.csv)를 기준으로 수동 검토한다.
- 오타 이외 판정에 잘못 들어간 수정안: 0행.
- 중복 candidate_id: 0건.
- 후보 목록에 없는 candidate_id: 0건.
- 결과 형식 오류: 0건.

## 산출물

- 전체 매핑: `/Users/gilsek/Documents/Codex/2026-07-28/apk-lspatch/work/translation/strict_translation_review_merged.csv`
- 수정/재검토 후보: `/Users/gilsek/Documents/Codex/2026-07-28/apk-lspatch/work/translation/strict_translation_action_candidates.csv`
- 오타 수정 후보만: `/Users/gilsek/Documents/Codex/2026-07-28/apk-lspatch/work/translation/strict_translation_typo_candidates.csv`

다음 단계는 이 노트와 CSV를 검토한 뒤, 승인된 항목만 별도 적용 파일에 반영하는 것이다.
