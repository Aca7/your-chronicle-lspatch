# Your Chronicle 한국어패치기

현재 배포판은 **v0.2.8 버튼 기호 보존판**입니다. [패치기 다운로드](https://github.com/Aca7/your-chronicle-lspatch/releases/tag/korean-patcher-v0.2.8) · [원인·검증 기록](../docs/UI_CONTROL_SYMBOLS_2026-12-23.md)

**v0.2.8**은 일시정지 표시 `ll`과 드래그 핸들 `lll`이 비워지는 문제를 수정했습니다. 복구된 원본의 별도 출력본에서 기호 14곳과 버튼 컴포넌트 보존, 재적용 무변경을 검증했습니다. **이전 패치로 표시가 사라졌다면 Steam 게임 파일 무결성 검사로 원본을 복구한 뒤 적용해 주세요.**

승인된 대사 155필드를 반영했습니다. 주교의 입니다·합니다체와 인물별 말투를 구분하고 직접 인용문·화자 전환을 보존했습니다. 현재 설치본에서 적용 및 재적용 무변경을 검증했습니다.

사용자 확정 아이템 이름 53종과 2.8.3·2.8.4 패치 이력·누락 설명을 반영했습니다. 현재 설치본에서 번역표 165필드·고정 UI 4곳의 변경과 재적용 무변경을 검증했습니다. 이전 v0.2.5의 상·하위 버전 호환 기능도 포함합니다.

v0.2.5는 버전 번호와 과거 스크립트 ID를 고정하지 않습니다. 현재 클라이언트의 MonoScript 클래스·어셈블리·직렬화 정보를 확인하고, 폰트·머티리얼·아틀라스·셰이더의 현재 ID에 맞춰 참조를 다시 연결합니다. UI는 구조 해시가 달라져도 현재 이름·이벤트 필드를 읽어 문자열만 수정하며, 새 필드와 현재 참조는 보존합니다.

실제 Windows 2.8.4와 **2.8.3/2.8.5를 모의한 변경 자산**에서 검증했습니다. 두 모의 자산은 해당 Steam 버전의 실제 원본이 아닙니다. 자세한 범위는 [v0.2.5 검증 기록](../docs/RELEASE_0.2.5_VALIDATION.md)을 참고해 주세요.

1. 게임과 Steam 업데이트가 끝난 뒤 게임을 완전히 종료합니다.
2. [v0.2.8 ZIP](https://github.com/Aca7/your-chronicle-lspatch/releases/download/korean-patcher-v0.2.8/YourChronicle-KoreanPatcher-v0.2.8.zip)을 풀고 `한국어패치기.exe`를 실행합니다.
3. 게임 폴더를 확인하고 **한국어패치 적용**을 누릅니다. 필요한 경우 관리자 권한을 허용합니다.
4. 완료 후 게임을 직접 실행합니다.

Windows 10/11 x64 기본 .NET Framework 4.x를 사용하는 단일 EXE입니다. Python·최신 .NET 런타임·별도 패치 ZIP은 필요하지 않습니다. 인터넷 연결·로그인·게임 자동 실행 기능은 없습니다. 기본 Framework가 제거되거나 손상된 환경에서는 실행되지 않습니다.

## 이번 배포판

일본어 원문과 도움말을 기준으로 549개 번역 필드를 정리했습니다. 확정 이름은 **그림힐트·엘루이시아·일사·이오나·길링**이며, 속성·마법 수업·교관·칭호·추가 효과·시스템 용어를 맞췄습니다. 승인된 세 의미 교정과 YC 기반 KOR 아이콘도 포함합니다.

[배포 설명](RELEASE_NOTES.md) · [일본어 기준](../docs/JAPANESE_TRANSLATION_STANDARD.md) · [용어집](../work/translation/japanese_help_glossary.csv) · [변경 전후](../work/translation/japanese_help_term_repairs.csv)

## 마이너 업데이트 처리

- 현재 클라이언트에서 호환되는 번역표·UI·폰트 객체만 처리합니다. 버전 번호나 파일 전체 해시만으로 차단하지 않습니다.
- 번역표는 동일 테이블·ID·필드의 일본어 원문을 우선 대조합니다. 영어가 같아도 일본어가 바뀌면 옛 번역을 재사용하지 않습니다.
- 현재 버전 이력과 새 행·객체·참조·게임 수치를 보존합니다. 지원하지 않는 항목은 건너뛰고 결과에 표시합니다.
- 스크립트/폰트/셰이더 ID와 외부 참조 번호가 바뀌어도 현재 객체를 찾아 연결합니다. UI 구조 해시 변경과 문자열 뒤의 새 필드도 허용합니다.
- 필수 폰트의 실제 직렬화 형식이 달라지거나 스크립트 클래스가 일치하지 않으면 쓰기 전에 중단합니다. 지원 여부를 버전 번호로 결정하지 않습니다.
- 원본 백업은 만들지 않으며 복구는 Steam 게임 파일 무결성 검사로 합니다. 적용 중에는 게임이나 패치기를 종료하지 마세요.

## 빌드

개발 환경에만 Python/UnityPy, 검증된 r3 자산과 AssetsTools.NET 3.0.5 net40이 필요합니다.

1. r3 릴리스 ZIP을 별도 폴더에 풀고 `build-manifest.json`과 `YourChronicle_Data`의 위치를 유지합니다.
2. Python에 UnityPy를 설치하고 `work/tools`, `repatcher`를 `PYTHONPATH`에 추가합니다.
3. `python repatcher/export_data.py --assets <r3 Data 폴더>`로 검증된 기본 `data.gz`를 만듭니다. 기본 팩을 번역 수정본으로 덮어쓰지 않습니다.
4. 검토 규칙을 수정한 경우 `python repatcher/review_japanese_terms.py`로 CSV를 재생성하고 변경 전후를 확인합니다. 원문 매칭 정보 `ui-sources.gz`는 저장소에 포함되어 있습니다.
5. 현재 `repatcher/YourChronicle.ico`는 KOR 표시를 추가한 사용자 수정본입니다. 게임 원본을 별도로 추출하려면 `./repatcher/extract_game_icon.ps1 -GameExe <YourChronicle.exe 경로> -Output <별도 ICO 경로>`를 실행합니다.
6. PowerShell에서 `./repatcher/build.ps1 -AssetsToolsPath <AssetsTools.NET.dll 경로>`를 실행합니다. 옵션을 생략하면 NuGet 전역 캐시에서 찾습니다. Windows 기본 .NET Framework C# 컴파일러를 사용합니다.
7. `repatcher/dist/한국어패치기.exe` 하나를 배포합니다.

일반 빌드는 현재 추가 번역·장소명·일본어 검토 CSV를 모두 내장합니다. 아이콘만 갱신할 때는 `-PreserveEmbeddedResourcesFrom <기존 EXE>`로 이전 내장 데이터를 유지할 수 있습니다. v0.2.4 통합판은 이 옵션 없이 빌드합니다.

v0.2.6은 `work/translation/current_ko_review.csv`의 현행 일본어·영어 원문 매칭 번역과 `work/translation/untranslated_2026-12-18/static_repairs_review.csv`의 검토된 고정 UI 변경도 내장합니다. 일반 빌드를 해야 이 변경이 반영됩니다. 아이템 선택 및 실제 변경 전·후는 `item_name_decisions_2026-12-18` 대장과 `current_ko_review.csv`를 보존해 추적합니다.

## 검증

- `verify.ps1 -GamePath <게임 폴더>`: 격리된 복사본의 실제 교체·재적용 무변경·게임 원본 해시 보존.
- `audit_result.py <원본 Data> <시험 Data> [r3 Data]`: 독립 UnityPy 구현으로 모든 번역·원문·행·게임 데이터·객체·변경 범위를 대조합니다.
- `minor_regression.py <원본 Data>`: 새 객체·외부 참조·행·변경 UI·해석 불가 표·없는 보조 파일 및 필수 폰트 불일치를 시험합니다.
- `compatibility_regression.py <원본 Data>`: 모의 하위/상위 버전, 스크립트·폰트·셰이더·외부 참조 재배치, 미등록 UI 구조 해시, 새 필드 보존, 가변 이름/이벤트 뒤의 문구, 재적용 무변경을 시험합니다. IL2CPP 입력은 검증 대상 원본 클라이언트에서 읽습니다.

`font-pointers.csv`의 오프셋은 게임 입력이 아니라 **내장 r3 폰트 템플릿**의 포인터 위치입니다. 템플릿 객체 SHA-256을 매번 대조하며, 내장 폰트 데이터가 달라지면 형식에 맞춰 이 목록도 재생성해야 합니다. 현재 클라이언트의 포인터 위치에 과거 오프셋을 적용하지 않습니다.

개발 옵션: `--self-test`, `--stage <Data> <새 출력 폴더>`, `--apply <게임 폴더>`, `--report <결과 파일>`. `--stage`는 입력 파일을 바꾸지 않습니다. `--apply`는 지정한 게임 폴더에 직접 적용합니다.
