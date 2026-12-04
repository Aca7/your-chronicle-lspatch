# Your Chronicle Windows 한국어 패치 — Aca7

Steam Windows **게임 2.8.1 / build 27079809**용 비공식 호환·추가 번역 포크입니다.

- 다운로드: [Windows 2.8.1 r3 릴리스](https://github.com/Aca7/your-chronicle-lspatch/releases/tag/windows-2.8.1-r3)
- 원본 한글 패치·도구: [gilsek/your-chronicle-lspatch](https://github.com/gilsek/your-chronicle-lspatch)
- 원본 릴리스: [gilsek Releases](https://github.com/gilsek/your-chronicle-lspatch/releases)
- 이 포크는 Windows만 지원합니다. 원작자의 공식 릴리스와는 별개입니다.

기존 번역을 2.8.1 자산에 이식하고 **2.8.0 신규 콘텐츠 429개 필드**를 검토해 425개 필드에 한국어를 추가했습니다. r3에서는 아버지·로렘 대화 등 누락과 변경 원문을 포함해 183개 필드를 수정하고 정적 UI 텍스트 613개를 번역·정리했습니다. 번역 테이블 74개에서 미해결 번역 대상 영문과 빈 번역은 0개이며, HP·ED1·단축키·단위·코드·브랜드·후원자 이름 등은 보존했습니다. 실제 게임 실행과 모든 진행 분기의 화면 확인은 아직 수행하지 않았습니다.

## 설치

릴리스에서 `your-chronicle-windows-2.8.1-ko-r3.zip`을 받아 별도 폴더에 풀고, `README.txt`를 따라 설치하세요. 설치기는 원본 또는 r1/r2/r3 파일 해시를 검사한 뒤 적용합니다. 다른 게임 버전에는 설치하지 마세요. 제거는 Steam 게임 파일 무결성 검사로 할 수 있습니다.

자세한 변경 사항은 [릴리스 설명](windows-release/RELEASE_NOTES.md), 번역 목록은 [2.8.0 신규 번역](work/translation/windows_2.8.0_additions.csv)을 참고하세요. 기반은 v1.006 번역 자산과 2.7.15 보정이며, 원본 v1.011 전체 번역 반영본은 아닙니다.

r3의 [매칭·번역 지침](docs/WINDOWS_TRANSLATION_RULES.md), [추가 용어집](work/translation/fantasy_glossary.windows_2.8.1.csv), [대사 대조표 188개](work/translation/dialogue_reference.windows_2.8.1.csv), [전수 검사 보고서](work/translation/windows_2.8.1_translation_audit.json)도 함께 제공합니다.

---

# 원본 프로젝트의 기존 안내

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
