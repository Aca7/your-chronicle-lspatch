# Your Chronicle 한글 패치 v1.003

v1.002 커밋 `16f5fa9`의 APK를 입력으로 사용해 모바일 파티 상태 헤더 표기를 정리한 빌드다.

적용 내용:

- `물리 공격` → `물공`
- `물리 방어` → `물방`
- `마법 공격` → `마공`
- `마법 방어` → `마방`
- 네 헤더의 글자 크기·기본 크기·줄간격을 `이름` 헤더와 동일하게 조정

헤더의 기존 위치·셀 정렬, 스킬 값 정렬, PC 템플릿 및 기타 UI는 변경하지 않았다.

설치:

```sh
adb install-multiple your-chronicle-2.7.13-full-ko-signed.apk split_config.arm64_v8a-ko-signed.apk
```
