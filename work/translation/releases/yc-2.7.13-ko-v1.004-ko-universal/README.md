# Your Chronicle 한글 패치 v1.004 — 원본 병행 설치판

v1.004 ARM64 base APK와 split을 합친 단일 APK다. PC 수정본은 포함하지 않았다.

- 패키지: `com.SamuraiGames.YourChronicle.ko`
- 원본 패키지와 별도 설치 가능
- `arm64-v8a` 네이티브 라이브러리 포함
- split APK 없이 단독 설치 가능

설치:

```sh
adb install -r your-chronicle-2.7.13-ko-universal-signed.apk
```

지원 ABI는 `arm64-v8a`다. x86/x86_64 앱플레이어용 빌드는 포함하지 않았다.
