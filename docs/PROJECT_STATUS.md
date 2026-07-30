# 유어 크로니클 한글 패치 — 현재 프로젝트 상태

최종 갱신: 2026-07-30

## 기준판

- 릴리스: `yc-2.7.13-ko-v1`
- 게임 버전: Android `2.7.13`
- 패키지: `com.SamuraiGames.YourChronicle`
- 설치 가능한 기준 APK: `work/translation/releases/yc-2.7.13-ko-v1/`
- 상태: 패드 설치 및 타이틀 화면·게임 내부 주요 화면 확인 완료

이 기준판을 이후 번역, 글리프, 레이아웃 수정의 시작점으로 사용한다. APK의 SHA-256은 릴리스 폴더의 `manifest.json`에 기록되어 있다.

## 주요 기술 구성

- Android Unity 게임이며 실행 코드는 IL2CPP로 빌드되어 있다.
- Unity serialized asset을 `UnityPy`와 IL2CPP metadata 기반 TypeTree로 읽고 재저장한다.
- 텍스트는 Unity `TextAsset`을 추출해 영어·중국어·일본어·한국어를 한 행에 둔 CSV workbook으로 관리한다.
- 번역은 키라우터 초벌 결과, 판타지 용어 사전, 오타·마크업 검토 기록을 거쳐 TextAsset에 주입한다.
- TMP 폰트와 메뉴·행동 버튼·스킬 UI는 `sharedassets0.assets`, `sharedassets1.assets`, `level0`, `level1`을 대상으로 패치한다.
- APK는 기본 APK와 `arm64-v8a` split APK로 구성되며 `zipalign`, `apksigner`, `adb install-multiple`로 검증한다.
- 현재 기준판은 LSPatch 모듈이 아니라 직접 수정·재서명한 APK 방식이다.

## 폰트 기준

- 적용 폰트: `work/fonts/naver/NanumBarunGothic.ttf`
- 한글 글리프 1,237자와 일본어 열에서 필요한 한자 1,907자를 보존한다.
- 사용하지 않는 중국어 CJK 글리프는 제거한다.
- 공통 글리프 셀: `41×41`
- TMP 메트릭: 폭 `40`, 높이 `40`, `BearingX 0.5`, `BearingY 33`, advance `35.69`

개별 글자별 임시 보정이나 한글 10% 확대 POC는 기준판에 적용하지 않는다. 현재 공통 셀 기반 폰트를 확정 기준으로 삼는다.

## 최종 확정 레이아웃

- 메인 메뉴, 지역, 분노, 그림, 오만, 상점, 스토리, 파티, 일과 메뉴 제목을 가로 중앙 정렬한다.
- `루틴 메뉴`는 `일과 메뉴`로 통일한다.
- 상단 행동 탭 5개를 중앙 정렬한다.
- 런타임 생성 행동 버튼 템플릿 3종의 글꼴 크기를 기존 대비 `0.965`배로 줄인다. 긴 문구만 따로 축소하지 않는다.
- 파티와 예약 스킬명은 가로 중앙 정렬한다.
- 예약 스킬 템플릿은 세로 `Middle` 정렬과 대응 파티 템플릿의 TMP 스타일·세로 RectTransform 값을 사용한다.

주요 패치 스크립트와 컴포넌트 path ID는 원본 작업 폴더의 동일한 문서에서 관리하며, 재현용 도구는 `work/tools/`에 보존한다.

## 검증 및 남은 이슈

- `apksigner` 검증, `adb install-multiple` 설치, 타이틀 화면, 게임 내부 주요 UI 확인 완료.
- 일부 영문, 예: `Unlock`,은 원문 범주 확인 후 추가 번역할 수 있다.
- 긴 문구가 들어가는 개별 버튼·팝업은 실제 화면에 따라 추가 미세 조정할 수 있다.
- 결제·Play Billing 동작은 이 기준판의 범위가 아니며, 결제 우회나 구매 검증 변경은 적용하지 않는다.

## 프로젝트 보존 범위

반복 제작된 POC APK와 이전 빌드는 제외하고, 번역 원장·용어 사전·검증 기록·폰트·패치 스크립트·설치 가능한 기준 릴리스만 저장한다. 테스트용 서명키와 원본 키스토어는 저장소에 포함하지 않는다.
