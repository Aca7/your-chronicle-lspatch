# Your Chronicle 한글 패치 프로젝트

유어 크로니클 Android 2.7.13 한글 패치의 기준 프로젝트입니다.

## 현재 기준판

- 릴리스: `yc-2.7.13-ko-v1`
- 검증 APK: `work/translation/releases/yc-2.7.13-ko-v1/`
- 최신 후속 릴리스: `yc-2.7.13-ko-v1.001` (`Your Chronicle`, 모바일 버튼 `잠입`)
- 패키지: `com.SamuraiGames.YourChronicle`
- 기준판 상태: 패드 설치 및 타이틀·게임 내부 화면 확인 완료

이번 기준판에는 전체 번역 workbook, 판타지 용어 사전·검증 기록, 텍스트/폰트 패치 스크립트, 나눔바른고딕 원본 폰트, 서명된 최종 APK가 포함되어 있습니다.

현재 기술 구성과 확정 레이아웃은 [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md)에 정리되어 있습니다.

## 작업 원칙

`yc-2.7.13-ko-v1`을 이후 번역 수정과 글리프·레이아웃 조정의 출발점으로 사용합니다. APK를 다시 만들 때는 릴리스 폴더의 manifest와 SHA-256을 갱신합니다.

테스트용 키스토어, 원본 APK 추출물, UnityPy 가상환경, 대형 중간 빌드 디렉터리는 저장소에서 제외했습니다. 서명키는 저장소에 넣지 않습니다.

## 설치

분할 APK 두 개를 함께 설치합니다.

```sh
adb install-multiple \
  work/translation/releases/yc-2.7.13-ko-v1/your-chronicle-2.7.13-full-ko-signed.apk \
  work/translation/releases/yc-2.7.13-ko-v1/split_config.arm64_v8a-ko-signed.apk
```

기존 공식 앱과 서명이 다르면 기존 앱을 먼저 삭제해야 합니다. 세이브 데이터 보존 여부를 확인한 뒤 진행합니다.

## 폴더 안내

- `work/tools/`: 추출·번역 workbook·텍스트·폰트·APK 빌드 도구
- `work/translation/`: 번역 원장, 용어 사전, 검증 기록
- `work/fonts/naver/`: 적용에 사용한 나눔바른고딕 원본 폰트
- `work/translation/releases/`: 설치 가능한 기준 릴리스
- `docs/`: 프로젝트 운영 메모
