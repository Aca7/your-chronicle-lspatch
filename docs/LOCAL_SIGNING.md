# 로컬 서명키 운영

업데이트 설치가 가능하도록 모든 후속 APK는 동일한 서명키로 서명한다.

- 키스토어: `work/translation/keys/your-chronicle-release.jks`
- 키체인 서비스: `yc-your-chronicle-release`
- 별칭: `your_chronicle_release`
- 서명용 JDK: Homebrew `openjdk@17`
- 현재 JDK 경로: `/opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home`

키스토어 파일은 `.gitignore`로 저장소에서 제외하고, 비밀번호는 macOS 키체인에만 보관한다. 빌드·서명 도구는 비밀번호를 출력하거나 명령행 인자로 노출하지 않는다.

`work/tools/sign_apk_with_keychain.py`가 `JAVA_HOME`, `/usr/libexec/java_home`, Homebrew `openjdk@17` 경로 순서로 JDK를 자동 탐색한다. 따라서 서명할 때 매번 `JAVA_HOME`을 직접 지정할 필요가 없다.

현재 설치본이 분실된 임시 테스트 키로 서명되어 있으면, 새 키로 전환하는 한 번에 한해 삭제 후 설치가 필요하다. 전환이 끝난 뒤에는 동일 키로 서명한 APK를 `adb install-multiple`로 덮어써서 업데이트한다.
