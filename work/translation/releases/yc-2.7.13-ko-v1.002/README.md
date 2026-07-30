# Your Chronicle 한글 패치 v1.002

v1.001 커밋 `78bc7c0`의 APK를 입력으로 사용해 모바일 파티 스킬 값 정렬을 추가한 빌드다.

적용 내용:

- 메인 타이틀 `유어 크로니클` → `Your Chronicle`
- 모바일 던전 `Sneak`: `은신` → `잠입`
- 파티의 `기본 스킬`·`장착 스킬` 실제 값 4개 가로 중앙정렬
- 대기실 스킬 값의 TMP 세로 정렬을 `Middle`로 변경
- 대기실 스킬 값 박스의 세로 RectTransform을 파티 값 박스 기준으로 보정

헤더, `General`, PC 레이아웃 및 기타 UI는 변경하지 않았다.

설치:

```sh
adb install-multiple your-chronicle-2.7.13-full-ko-signed.apk split_config.arm64_v8a-ko-signed.apk
```
