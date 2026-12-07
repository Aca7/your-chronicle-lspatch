# Windows 한글패치 재적용기

C# / Windows Forms로 만든 단일 실행 파일입니다. Python이나 별도 .NET 런타임을 동봉하지 않고 Windows 10/11 x64의 .NET Framework 4.x를 사용합니다.

[실행 파일 다운로드](https://github.com/Aca7/your-chronicle-lspatch/releases/download/windows-2.8.1-r3/ChronicleRepatcher-v0.1.0.exe) · [릴리스 안내](https://github.com/Aca7/your-chronicle-lspatch/releases/tag/windows-2.8.1-r3)

## 사용법

1. Steam 업데이트가 끝나면 게임을 완전히 종료합니다.
2. `ChronicleRepatcher.exe`를 실행합니다.
3. 자동으로 찾은 게임 폴더를 확인하고 **한글패치 재적용**을 누릅니다. 필요한 경우 관리자 권한을 허용합니다.
4. 완료 메시지가 나오면 게임을 직접 실행합니다.

검증한 결과만 게임 파일에 바로 적용하며, 원본 백업은 만들지 않습니다. 적용 중에는 프로그램을 닫거나 게임을 실행하지 마세요.

## 지원 범위

- Windows판 r3 / 2.8.1 번역을 내장합니다. 같은 번역 데이터를 사용하는 이후 업데이트에 재적용합니다.
- Steam 빌드 번호를 바꾸지 않습니다. 현재 게임의 번역표에서 ID, 영어·일본어 문구와 필드가 맞는 기존 번역을 복원합니다.
- 새로 생기거나 매칭할 수 없는 문구는 기존 한글 또는 원문을 유지합니다. 새 번역을 생성하지 않습니다.
- 현재 업데이트의 행, ID, 게임 수치, 번역 이외 자산을 보존합니다.
- 폰트·UI 파일은 검증된 2.8.1 원본 및 r1/r2/r3 상태만 지원합니다. 이 파일의 구조가 바뀌거나 Unity 자산 버전이 바뀌면 중단합니다. 모든 향후 업데이트를 보장하지는 않습니다.
- 적용 전 전체 검증과 입력 파일 변경 검사를 수행하고 파일별로 교체합니다. 여러 파일을 교체하는 동안 전원이 꺼지는 경우까지 묶어서 복구하는 기능은 없습니다.
- 인터넷 연결, 로그인, 게임 자동 실행 기능은 없습니다. 출처와 라이선스는 EXE의 **출처 · 라이선스**에 포함되어 있습니다.

## 빌드

개발 시에만 Python/UnityPy, 검증된 r3 자산과 AssetsTools.NET 3.0.5 net40이 필요합니다. 실행 파일을 사용하는 분은 이 준비가 필요하지 않습니다.

1. r3 릴리스의 `your-chronicle-windows-2.8.1-ko-r3.zip`을 별도 폴더에 풉니다. `build-manifest.json`과 `YourChronicle_Data` 폴더의 위치를 유지합니다.
2. Python 환경에 `UnityPy`를 설치하고 저장소의 `work/tools`를 `PYTHONPATH`에 포함합니다. 기존 개발 환경에서는 `pydeps`도 함께 포함합니다.
3. `python repatcher/export_data.py --assets <압축을 푼 폴더>/YourChronicle_Data`를 실행합니다. 검증된 입력 해시를 확인하고 `repatcher/data.gz`를 생성합니다. 옵션을 생략하면 `output-r3`를 사용합니다.
4. NuGet의 `AssetsTools.NET` 3.0.5 패키지에서 `lib/net40/AssetsTools.NET.dll`을 준비합니다.
5. PowerShell에서 `./repatcher/build.ps1 -AssetsToolsPath <DLL 경로>`를 실행합니다. 옵션을 생략하면 사용자 NuGet 전역 캐시를 찾습니다. Windows의 .NET Framework C# 컴파일러를 사용합니다.
6. `repatcher/dist/ChronicleRepatcher.exe` 하나를 배포합니다.

번역 데이터와 알려진 폰트/UI 프로필을 함께 GZip 압축하고, 작은 net40 자산 라이브러리를 EXE 리소스로 내장합니다. 디버그 정보와 외부 런타임을 제외합니다. 용량 절감을 위해 실행 시 데이터를 메모리에서 풉니다.

## 검증

`verify.ps1`은 현재 게임의 자산을 별도의 테스트 폴더에 복사해 실제 적용, 두 번째 실행의 무변경 상태, 알 수 없는 프로필 차단 및 원본 파일 해시 보존을 검사합니다. 실제 게임에는 적용하지 않습니다.

개발용 명령:

```text
ChronicleRepatcher.exe --self-test --report result.txt
ChronicleRepatcher.exe --stage <Data 폴더> <새 출력 폴더> --report result.txt
ChronicleRepatcher.exe --apply <게임 폴더> --report result.txt
```

`--stage`는 대상 파일을 바꾸지 않습니다. `--apply`는 대상 게임 폴더를 직접 수정합니다.
