# Your Chronicle 한글 패치 프로젝트

유어 크로니클 한글 패치의 기준 프로젝트입니다.

## 현재 기준판

- 확정 기준: `v1.008`
- 기준 플랫폼: Steam Mac판
- 게임 버전: `2.7.14`
- 기준판 상태: 현재 Steam 설치본 적용 및 PC·모바일 레이아웃 확인 완료
- 향후 대상: Steam PC판과 Android APK

이번 기준판에는 전체 번역 workbook, 판타지 용어 사전·검증 기록, 텍스트/폰트/레이아웃 패치 스크립트와 Pretendard Regular 원본 폰트가 포함되어 있습니다.

현재 기술 구성과 확정 레이아웃은 [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md)에 정리되어 있습니다.

## 한글화 화면

패드 메인 화면의 한글화 적용 예시입니다.

![패드 메인 화면 한글화 예시](docs/images/your-chronicle-main-screen-ko.png)

## 작업 원칙

이후 작업의 기준은 Git 태그 `v1.008`과 현재 패치 코드입니다. Steam PC판과 APK는 각각의 깨끗한 최신 클라이언트를 기반으로 다시 빌드하며, Mac 완성 자산이나 이전 빌드 산출물을 입력으로 재사용하지 않습니다. 자세한 기준은 [v1.008 기준점](docs/PROJECT_BASELINE.md)에 기록되어 있습니다.

파티 헤더는 숫자 글자의 위치가 아니라 실제 값 셀의 경계와 중심을 기준으로 맞춥니다. PC·모바일 파티와 예비 파티를 모두 검증하며, 스킬 값은 가로·세로 중앙 정렬합니다. 모바일 `Level`은 상태 화면에만 표시되어 스킬 값과 겹치지 않아야 합니다.

테스트용 키스토어, 원본 APK 추출물, UnityPy 가상환경, 대형 중간 빌드 디렉터리는 저장소에서 제외했습니다. 서명키는 저장소에 넣지 않습니다.

## 기존 배포판 설치 참고

`v1.008`은 현재 Mac 기준 소스이며, 이를 기반으로 한 Steam PC판과 APK는 플랫폼별 깨끗한 최신 클라이언트에서 별도로 제작한다. 아래 항목은 이전 배포판 설치 참고다.

### 이전 Steam PC판

Steam PC 한패는 GitHub Release의 `your-chronicle-pc-ko-full-20260730.zip`을 내려받아 게임 설치 폴더에 그대로 압축 해제합니다. 자세한 내용은 [PC 배포 안내](docs/PC_RELEASE.md)를 참고합니다.

원본 앱을 유지한 채 설치하려면 단일 APK 병행 설치판을 사용합니다.

```sh
adb install -r \
  work/translation/releases/yc-2.7.13-ko-v1.003-ko-universal/your-chronicle-2.7.13-ko-universal-signed.apk
```

패키지명이 다르므로 원본 앱과 별도 앱으로 설치되며, Unity 세이브 경로도 분리됩니다.

분할 APK 기준판을 직접 설치해야 하는 경우에만 아래 명령을 사용합니다.

```sh
adb install-multiple \
  work/translation/releases/yc-2.7.13-ko-v1.003/your-chronicle-2.7.13-full-ko-signed.apk \
  work/translation/releases/yc-2.7.13-ko-v1.003/split_config.arm64_v8a-ko-signed.apk
```

기존 공식 앱과 서명이 다르면 기존 앱을 먼저 삭제해야 합니다. 세이브 데이터 보존 여부를 확인한 뒤 진행합니다.

## 폴더 안내

- `work/tools/`: 추출·번역 workbook·텍스트·폰트·APK 빌드 도구
- `work/translation/`: 번역 원장, 용어 사전, 검증 기록
- `work/fonts/pretendard/`: 적용에 사용한 Pretendard Regular 원본 폰트와 라이선스
- `work/translation/releases/`: 설치 가능한 기준 릴리스
- `docs/`: 프로젝트 운영 메모
