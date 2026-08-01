# Your Chronicle 한글 패치 v1.004 — GitHub 배포

GitHub 릴리즈에는 아래 단일 APK 2개만 올리면 된다. PC 수정본은 포함하지 않았다.

1. `your-chronicle-2.7.13-ko-overwrite-universal-signed.apk` — 원본 앱 덮어쓰기용
2. `your-chronicle-2.7.13-ko-universal-signed.apk` — 원본과 병행 설치용

기존 `base APK + split APK`는 하나의 설치 세트인 기술용 산출물이며, 별도 배포 옵션이 아니다.

적용 내용:

- `free` → `파티 여부 무관`
- 직역투로 남아 있던 6개 설명 문장 수정
- `이번에는 마왕을 확실히 쓰러뜨리자.` 문장 확인

원본 앱 덮어쓰기용 설치:

```sh
adb install -r your-chronicle-2.7.13-ko-overwrite-universal-signed.apk
```

병행 설치용 설치:

```sh
adb install -r your-chronicle-2.7.13-ko-universal-signed.apk
```

두 APK 모두 `arm64-v8a`용이다.
