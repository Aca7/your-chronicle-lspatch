# Your Chronicle 한글 패치 프로젝트

유어 크로니클 Android 2.7.13 한글 패치의 기준 프로젝트입니다.

## 현재 기준판

- 최신 추적 릴리스: `yc-2.7.13-ko-v1.003`
- 릴리스 입력 APK: `work/translation/releases/yc-2.7.13-ko-v1.003/`
- 기본 패키지: `com.SamuraiGames.YourChronicle`
- 원본 병행 설치 패키지: `com.SamuraiGames.YourChronicle.ko`
- 기준판 상태: 패드 설치 및 타이틀·게임 내부 화면 확인 완료

이번 기준판에는 전체 번역 workbook, 판타지 용어 사전·검증 기록, 텍스트/폰트 패치 스크립트, 나눔바른고딕 원본 폰트, 서명된 최종 APK가 포함되어 있습니다.

현재 기술 구성과 확정 레이아웃은 [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md)에 정리되어 있습니다.

## 한글화 화면

패드 메인 화면의 한글화 적용 예시입니다.

![패드 메인 화면 한글화 예시](docs/images/your-chronicle-main-screen-ko.png)

## 작업 원칙

이후 작업의 기준은 Git의 최신 커밋과 현재 패치 코드입니다. 릴리스 APK는 읽기 전용 입력으로만 사용하고, APK 산출물은 빌드마다 새 임시 폴더에서 생성합니다. 이전 빌드 산출물을 다음 빌드의 작업 결과로 재사용하지 않습니다.

모바일 파티 헤더는 실제 값 행의 셀 경계를 기준으로 중앙정렬합니다. 숫자 글자의 중심을 기준으로 잡지 않으며, `이름·레벨·HP·물·공·물·방·마·공·마·방` 헤더의 글자 크기를 기존 `이름` 크기에 맞춰 동일하게 유지합니다. PC 템플릿은 모바일 수정 대상에 포함하지 않습니다.

테스트용 키스토어, 원본 APK 추출물, UnityPy 가상환경, 대형 중간 빌드 디렉터리는 저장소에서 제외했습니다. 서명키는 저장소에 넣지 않습니다.

## 설치

### PC판

PC판은 GitHub Release의 `your-chronicle-pc-ko-final-20260730.zip`을 내려받아 Steam 게임 설치 폴더에 그대로 압축 해제합니다. 압축파일 안의 `YourChronicle_Data/level1`이 기존 파일을 교체하면 설치가 끝납니다. 자세한 내용은 [PC 배포 안내](docs/PC_RELEASE.md)를 참고합니다.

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
- `work/fonts/naver/`: 적용에 사용한 나눔바른고딕 원본 폰트
- `work/translation/releases/`: 설치 가능한 기준 릴리스
- `docs/`: 프로젝트 운영 메모
