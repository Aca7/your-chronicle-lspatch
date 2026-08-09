# Your Chronicle 한글 패치 v1.008 기준점

2026-08-09에 Steam Mac·Windows판과 Android 게임 `2.7.14`에서 실행·화면 확인한 Pretendard 한글 패치를 `v1.008` 기준점으로 확정한다.

## 확정 기준

- 기준 태그: `v1.008`
- 기준 플랫폼: Steam Mac판
- 게임 버전: `2.7.14`
- Steam build ID: `24582131`
- 빌드 진입점: `work/tools/build_mac_v1006_port.py`
- 대상 클라이언트 원본 정보: `work/translation/mac_2.7.14_source.json`
- 번역 추가분: `work/translation/mac_2.7.14_overrides.csv`
- 한글 폰트: `work/fonts/pretendard/Pretendard-Regular.ttf`

공식 `v1.006` 릴리스는 검증된 번역·폰트의 읽기 전용 입력이며, 게임 자산의 기준은 깨끗한 Steam `2.7.14` 클라이언트다. 설치된 패치 파일이나 과거 중간 산출물을 다음 빌드의 입력으로 사용하지 않는다.

## 확인된 내용

- 현재 Steam Mac 설치본에서 번역, 한글 폰트, 정적 라벨과 메뉴 헤더를 확인했다.
- 메인 메뉴·지역·즉시 행동을 포함한 주요 섹션 헤더를 중앙 정렬했다.
- PC와 모바일 파티·예비 파티의 상태 및 스킬 열을 공용 헤더 경계에 맞췄다.
- 파티 스킬 값 8개를 가로·세로 중앙 정렬하고 예약 행의 레거시 `TopLeft`를 제거했다.
- 모바일 `Level`을 `statusCanvas` 내부에 두어 스킬 화면에서 기본 스킬 값과 겹치지 않게 했다.
- 빌드 도구는 고정된 과거 path ID 대신 현재 자산의 이름과 계층으로 파티 대상을 찾는다.
- 기존 중국어 TMP 폰트 오브젝트의 현재 ID와 MonoBehaviour 헤더만 보존하고, Pretendard 86pt의 실제 글자별 메트릭과 SDF atlas를 새로 생성한다.
- 과거 나눔바른고딕 원본과 단독 보정 패처는 기준점에서 제거했다.

## Android 이식 결과와 향후 Steam PC판 원칙

1. Android는 패드의 깨끗한 공식 2.7.14 split APK를 추출해 별도로 빌드했다.
2. Mac 완성 자산은 복사하지 않고 번역 규칙·Pretendard 설정·이름 기반 레이아웃 변경만 Android 자산에 적용했다.
3. 공식 앱을 보존하기 위해 `.ko` 병행 설치 패키지로 만들었고 설치 APK 바이트 일치를 확인했다.
4. Steam PC판도 깨끗한 최신 클라이언트의 자산 구조와 IL2CPP 코드를 다시 분석한다.
5. 대상 버전 원본 해시와 빌드 정보를 source manifest에 기록하고 플랫폼 생성 자산을 서로 입력으로 재사용하지 않는다.

플랫폼별 재현 명령과 금지 사항은 [BUILD_PLATFORMS.md](BUILD_PLATFORMS.md)를 기준으로 한다. Android는 원본 TMP 문자·glyph·used/free rect 구조와 CJK를 유지하고 필요한 슬롯만 한글로 교체한다. Mac/Windows용 전체 폰트 재생성 결과를 Android에 이식하지 않는다.

이 기준점 이후 변경은 `v1.008` 위에 쌓되, 플랫폼별 생성 자산과 릴리스 산출물은 서로 입력으로 재사용하지 않는다.
