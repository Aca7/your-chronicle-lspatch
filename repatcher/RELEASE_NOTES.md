# 한국어패치기 v0.2.6 — 아이템 명칭 통일·미번역 보완

2026-12-18에 현재 설치 게임에서 적용·검증했습니다.

[패치기 ZIP 다운로드](https://github.com/Aca7/your-chronicle-lspatch/releases/download/korean-patcher-v0.2.6/YourChronicle-KoreanPatcher-v0.2.6.zip)

- 사용자 확정 아이템 이름 53종을 관련 제작법·판매·최대치·퀘스트·설명·대사에서 통일했습니다.
- 2.8.3·2.8.4 패치 이력, 원죄 상한 처치 옵션, 방 확인 문구, 가려진 이름과의 대화 행동을 번역했습니다.
- 오프라인 보너스의 상세 설명·계산 예시와 단축키 슬롯 설명의 누락 내용을 보완했습니다.
- 번역표 165필드와 고정 UI 4곳을 수정했으며, 설치 후 재적용 결과는 변경 0개입니다.
- 원문 매칭으로 현재 버전의 검토 번역을 내장하고, 줄바꿈 차이만 있는 기존 번역은 보존합니다.

[상세 변경·검증 기록](../docs/TRANSLATION_UPDATE_2026-12-18.md) · [아이템 변경 전·후](../work/translation/item_name_decisions_2026-12-18/변경이력_검토대장.md)

---

# 한국어패치기 v0.2.5 — 상·하위 버전 호환 개선

[패치기 ZIP 다운로드](https://github.com/Aca7/your-chronicle-lspatch/releases/download/korean-patcher-v0.2.5/YourChronicle-KoreanPatcher-v0.2.5.zip)

게임과 Steam 업데이트가 끝난 뒤 게임을 완전히 종료하고, ZIP의 **한국어패치기.exe → 게임 폴더 확인 → 한국어패치 적용** 순서로 실행해 주세요. 기존 패처는 새 EXE로 교체하시면 됩니다. Windows 10/11 x64 기본 .NET Framework 4.x용이며 별도 런타임 설치는 필요하지 않습니다.

- 2.8.4 업데이트 후 `폰트 스크립트 참조가 변경됐습니다`로 중단되던 문제를 수정했습니다.
- 과거 스크립트 ID 비교를 현재 MonoScript 클래스·어셈블리·직렬화 정보 확인으로 교체했습니다.
- 폰트·아틀라스·머티리얼·셰이더 ID가 바뀌면 현재 객체에 맞춰 내장 폰트의 참조를 다시 연결합니다.
- UI 구조 해시를 특정 버전 목록에 고정하지 않고, 현재 문자열만 수정하며 추가 필드를 보존합니다. 컴포넌트 이름과 이벤트 때문에 문자열 위치가 이동한 경우도 처리합니다.
- 실제 2.8.4와 모의 2.8.3/2.8.5 변경 자산에서 번역·UI·폰트 적용 및 재적용 무변경을 확인했습니다. 모의 버전은 해당 Steam 빌드의 실제 원본이 아닙니다.
- 이전 버전과 최신 버전 모두 버전 번호로 차단하지 않습니다. 필수 폰트의 실제 직렬화 형식 변경이나 다른 스크립트 클래스는 출력 전 차단합니다.

[검증 기록](../docs/RELEASE_0.2.5_VALIDATION.md)

---

# 한국어패치기 v0.2.4 — 일본어 원문 기준 번역 정리

[패치기 ZIP 다운로드](https://github.com/Aca7/your-chronicle-lspatch/releases/download/korean-patcher-v0.2.4/YourChronicle-KoreanPatcher-v0.2.4.zip)

Windows 10/11 x64용 단일 EXE입니다. Windows 기본 .NET Framework 4.x를 사용하며 별도 Python·최신 .NET 설치는 필요하지 않습니다.

게임을 완전히 종료한 뒤 ZIP을 풀고 **한국어패치기.exe → 게임 폴더 확인 → 한국어패치 적용** 순서로 사용해 주세요. 기존 패치기를 사용하셨던 경우 새 EXE로 교체하고 다시 적용하면 됩니다.

## 번역 기준과 용어 통일

일본어 원문을 기준으로 번역표 74개를 재검토하고, 용어 혼용과 의미 차이가 확인된 **549개 번역 필드**를 정리했습니다.

- 속성명을 **불·물·바람·땅·번개·얼음·빛·어둠**으로 통일했습니다.
- 마법 수업·교관·마도서·마석·마력·복합 속성에도 같은 속성명을 적용했습니다.
- 캐릭터명을 **그림힐트·엘루이시아·일사·이오나·길링**으로 통일했습니다.
- **강완의 검사·얼음의 마제·정령술의 대가** 등 칭호를 관련 대사와 설명에서도 일관되게 사용하도록 수정했습니다.
- **신성한 저울·의지 자동 사용·가산 배율·곱연산 배율·재사용 대기시간·후일담·고정·레벨업** 등 시스템 용어를 정리했습니다.
- 도움말과 실제 항목에서 다르게 표시되던 추가 효과명을 맞추고, 일본어에 있던 중복 발동 수치와 곱연산 설명을 보완했습니다.

## 의미가 달라진 설명 수정

- 트렌트 설명에서 일본어에 없는 **액체로 된** 수식을 제거하고 **숙성된 과즙**으로 통일했습니다.
- 자동 레벨업 설명을 **한 번에 올릴 수 있는 양을 늘립니다**로 정리했습니다. 슬롯 수가 증가하지 않는다는 조건은 유지했습니다.
- 일부 대사에서 원문에 명시되지 않은 집단 소속 설명을 덧붙이지 않도록 수정했습니다.
- 일본어와 영어가 다른 대사는 일본어를 기준으로 정리하고, 원문 자체의 불일치는 검토 기록에 남겼습니다.

## 패치기 아이콘

- 파일·창·작업표시줄 아이콘을 **YC 게임 아이콘을 바탕으로 KOR 표시를 추가한 아이콘**으로 변경했습니다.
- 사용자가 수정한 현재 ICO 파일을 실행 파일과 창 아이콘에 동일하게 적용했습니다.

## 적용 기준과 검토 자료

- 영어가 같더라도 일본어가 변경된 문구에는 과거 번역을 재사용하지 않도록 매칭 기준을 보완했습니다.
- 대화 단계 번호와 임시·영구 효과 구분, 수치·변수·태그는 보존했습니다.
- 별도 **YourChronicle-Translation-Changes-v0.2.4.zip**에 확정 용어집·변경 전후 CSV·검토 JSON·근거 문서를 제공합니다.
- 현재 버전 이력과 게임 데이터를 보존하며 호환되는 항목만 적용합니다. 모든 향후 버전의 호환을 보장하지는 않습니다.
- 복구는 Steam 게임 파일 무결성 검사를 사용합니다.

전체 대사를 문장별로 재번역한 업데이트는 아닙니다. 확인된 용어 혼용과 의미 차이를 중심으로 수정했으며, 모든 진행 분기의 실제 플레이 화면을 검증한 것은 아닙니다.

[일본어 번역 기준](https://github.com/Aca7/your-chronicle-lspatch/blob/main/docs/JAPANESE_TRANSLATION_STANDARD.md) · [용어집](https://github.com/Aca7/your-chronicle-lspatch/blob/main/work/translation/japanese_help_glossary.csv) · [변경 전후](https://github.com/Aca7/your-chronicle-lspatch/blob/main/work/translation/japanese_help_term_repairs.csv) · [C# 소스·빌드 방법](https://github.com/Aca7/your-chronicle-lspatch/tree/main/repatcher)

원본 번역·도구: [gilsek/your-chronicle-lspatch](https://github.com/gilsek/your-chronicle-lspatch). Windows 호환·추가 번역 및 한국어패치기: [Aca7](https://github.com/Aca7). 원작자의 공식 릴리스와 별개인 Windows 전용 도구입니다.

## 배포 전 검증

- 74개 번역표와 검토 번역 549필드, 기존 2.8.2 추가 번역 9필드를 독립 대조했습니다.
- 재적용 시 파일 변경 0개, 현재 버전 이력·게임 수치·객체·태그·변수 보존을 확인했습니다.
- 마이너 업데이트 예외 처리와 필수 폰트 불일치 중단, 창 렌더링·아이콘 일치를 확인했습니다.

[검증 기록](https://github.com/Aca7/your-chronicle-lspatch/blob/main/docs/RELEASE_0.2.4_VALIDATION.md)
