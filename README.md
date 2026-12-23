# Your Chronicle 한글 패치 프로젝트

## Windows 한국어패치기 v0.2.8

일시정지 표시 6곳과 드래그 핸들 8곳이 비워지는 오류를 수정했습니다. 이전 버전의 번역 수정도 포함합니다. **이전 패치로 표시가 사라졌다면 Steam 게임 파일 무결성 검사로 원본을 복구한 뒤 v0.2.8을 적용해 주세요.**

- [v0.2.8 다운로드](https://github.com/Aca7/your-chronicle-lspatch/releases/tag/korean-patcher-v0.2.8)
- [사용법](repatcher/README.md) · [원인·검증 기록](docs/UI_CONTROL_SYMBOLS_2026-12-23.md)

아래는 이전 v0.2.7 대사 말투 검수판의 기록입니다.

## Windows 한국어패치기 v0.2.7

주교의 입니다·합니다체와 인물별 말투 판정을 반영해 대사 155필드를 수정했습니다. 직접 인용문과 화자 전환을 보존하고, 현행 게임 적용과 재적용 무변경을 검증했습니다.

- [v0.2.7 다운로드](https://github.com/Aca7/your-chronicle-lspatch/releases/tag/korean-patcher-v0.2.7)
- [사용법](repatcher/README.md) · [변경·검증 기록](work/translation/speech_register_2026-12-21/적용결과.md) · [대사 변경 전후](work/translation/speech_register_2026-12-21/applied_repairs.csv)

아래는 이전 v0.2.6 아이템 명칭 통일·미번역 보완판의 기록입니다.

## Windows 한국어패치기 v0.2.6

아이템 이름 53종을 사용자 확정 표기로 통일하고, 게임 2.8.3·2.8.4 패치 이력과 누락된 도움말을 번역했습니다. 번역표 165필드와 고정 UI 4곳을 수정했습니다.

- [v0.2.6 다운로드](https://github.com/Aca7/your-chronicle-lspatch/releases/tag/korean-patcher-v0.2.6)
- [사용법](repatcher/README.md) · [변경·검증 기록](docs/TRANSLATION_UPDATE_2026-12-18.md) · [아이템 변경 전후](work/translation/item_name_decisions_2026-12-18/변경이력_검토대장.md)

아래는 이전 v0.2.5 호환 개선판의 기록입니다.

## Windows 한국어패치기 v0.2.5

상·하위 버전 호환을 위해 과거 스크립트 ID와 UI 구조 해시 고정을 제거하고, 현재 참조를 읽어 폰트·UI를 적용합니다. 실제 2.8.4와 모의 하위/상위 자산 검증 범위는 [v0.2.5 검증 기록](docs/RELEASE_0.2.5_VALIDATION.md)에 정리했습니다.

- [v0.2.5 다운로드](https://github.com/Aca7/your-chronicle-lspatch/releases/tag/korean-patcher-v0.2.5)
- [사용법·빌드 방법](repatcher/README.md) · [변경 사항](repatcher/RELEASE_NOTES.md)

아래 v0.2.4는 이전 배포판의 번역 정리 내역입니다.

## Aca7 Windows 한국어패치기 v0.2.4

- [한국어패치기 다운로드](https://github.com/Aca7/your-chronicle-lspatch/releases/tag/korean-patcher-v0.2.4)
- [변경 사항](repatcher/RELEASE_NOTES.md) · [사용법·빌드 방법](repatcher/README.md)
- [일본어 번역 기준](docs/JAPANESE_TRANSLATION_STANDARD.md) · [용어집](work/translation/japanese_help_glossary.csv)

일본어 원문과 도움말을 기준으로 549개 번역 필드를 정리하고, 캐릭터명·칭호·속성·마법 수업·교관·시스템 용어를 통일했습니다. 승인된 의미 교정과 사용자 수정 YC KOR 아이콘을 포함합니다. Windows 10/11 x64 기본 .NET Framework 4.x용 단일 EXE이며, 별도 Python·최신 .NET 설치는 필요하지 않습니다.

원본 번역·도구: [gilsek/your-chronicle-lspatch](https://github.com/gilsek/your-chronicle-lspatch). Windows 호환·추가 번역 및 한국어패치기: [Aca7](https://github.com/Aca7). 아래는 원본 프로젝트의 기존 안내입니다.

---

유어 크로니클 한글 패치의 기준 프로젝트입니다.

## 현재 기준판

- 최신 릴리스: `v1.009`
- 기준 플랫폼: Steam Mac·Windows판, Android
- 게임 버전: `2.7.14`
- 기준판 상태: 세 플랫폼 적용·화면 확인 완료

이번 기준판에는 전체 번역 workbook, 판타지 용어 사전·검증 기록, 텍스트/폰트/레이아웃 패치 스크립트와 Pretendard Regular 원본 폰트가 포함되어 있습니다.

현재 기술 구성과 확정 레이아웃은 [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md)에 정리되어 있습니다.
Mac·Windows·Android의 서로 다른 입력과 명령은 [플랫폼별 빌드](docs/BUILD_PLATFORMS.md)에 고정했습니다.

## 한글화 화면

패드 메인 화면의 한글화 적용 예시입니다.

![패드 메인 화면 한글화 예시](docs/images/your-chronicle-main-screen-ko.png)

## 작업 원칙

이후 작업의 기준은 Git 태그 `v1.008`과 현재 패치 코드입니다. Steam PC판과 APK는 각각의 깨끗한 최신 클라이언트를 기반으로 다시 빌드하며, Mac 완성 자산이나 이전 빌드 산출물을 입력으로 재사용하지 않습니다. 자세한 기준은 [v1.008 기준점](docs/PROJECT_BASELINE.md)에 기록되어 있습니다.

파티 헤더는 숫자 글자의 위치가 아니라 실제 값 셀의 경계와 중심을 기준으로 맞춥니다. PC·모바일 파티와 예비 파티를 모두 검증하며, 스킬 값은 가로·세로 중앙 정렬합니다. 모바일 `Level`은 상태 화면에만 표시되어 스킬 값과 겹치지 않아야 합니다.

테스트용 키스토어, 원본 APK 추출물, UnityPy 가상환경, 대형 중간 빌드 디렉터리는 저장소에서 제외했습니다. 서명키는 저장소에 넣지 않습니다.

## Android 2.7.14

패드에서 추출한 공식 `base.apk`와 `arm64-v8a` split을 원본으로 사용하며, 입력 해시는 `work/translation/android_2.7.14_source.json`에 고정되어 있습니다. `work/tools/build_android_v1008.py`가 번역·Pretendard·정적 라벨·모바일 레이아웃을 현재 자산에 직접 적용합니다.

패드에는 공식 앱을 보존하고 `com.SamuraiGames.YourChronicle.ko` 패키지로 병행 설치했습니다. 게임 버전은 `2.7.14`, versionCode는 `6117`입니다. 설치 APK는 `v1.009` GitHub Release에 포함됩니다.

Android 폰트는 원본 CJK 폰트 테이블을 유지한 채 필요한 glyph 슬롯만 Pretendard 한글로 교체한다. PC/Mac용 전체 폰트 재생성 경로를 Android에 사용하면 안 된다.

## Steam Windows 2.7.14

Steam Windows 한패는 GitHub Release의 `your-chronicle-windows-ko-v1.009.zip`을 내려받아 게임 설치 폴더에 그대로 압축 해제합니다. 자세한 내용은 [PC 배포 안내](docs/PC_RELEASE.md)를 참고합니다.

## 폴더 안내

- `work/tools/`: 추출·번역 workbook·텍스트·폰트·APK 빌드 도구
- `work/translation/`: 번역 원장, 용어 사전, 검증 기록
- `work/fonts/pretendard/`: 적용에 사용한 Pretendard Regular 원본 폰트와 라이선스
- `docs/`: 프로젝트 운영 메모
