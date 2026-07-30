# Your Chronicle 한글 패치 v1.003 — 원본 병행 설치판

현재 Git 기준 `c86bf35`의 v1.003 APK를 바탕으로 만든 단일 APK다.

- 패키지: `com.SamuraiGames.YourChronicle.ko`
- 원본 패키지 `com.SamuraiGames.YourChronicle`와 별도 설치 가능
- `arm64-v8a` 네이티브 라이브러리를 APK 하나에 포함
- 기존 base/split APK를 따로 설치할 필요 없음

설치:

```sh
adb install -r your-chronicle-2.7.13-ko-universal-signed.apk
```

패키지명이 달라 Unity 세이브 경로도 원본과 분리된다. 원본 세이브를 자동으로 공유하거나 덮어쓰지 않는다.

지원 범위는 기존 빌드와 동일하게 Android 6.0(API 23) 이상, ARM64 기기다.
