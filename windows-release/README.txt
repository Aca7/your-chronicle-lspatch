Your Chronicle Windows 한국어 호환 패치
버전: windows-2.8.1-r3

지원: Steam Windows, 게임 2.8.1, Steam build 27079809
다른 게임 버전에 설치하지 마세요.

원본 한글 패치 제작: gilsek
https://github.com/gilsek/your-chronicle-lspatch
원본 릴리스: https://github.com/gilsek/your-chronicle-lspatch/releases
Windows 호환 수정 및 배포 준비: Aca7
https://github.com/Aca7/your-chronicle-lspatch

이 파일은 원작자의 공식 릴리스가 아닌 Windows 호환 수정본입니다.
기존 v1.006 번역 자산과 2.7.15 번역 보정에 기반합니다.
원본 v1.011의 모든 번역을 반영한 판본은 아닙니다.
2.8.1 자산 구조에 기존 한국어와 Pretendard 폰트, 정적 UI 및 레이아웃을 적용했습니다.
2.8.0 신규 콘텐츠의 번역 429개 필드를 추가했습니다.
r3에서 아버지와 용의 술을 마시는 대화, 로렘 대화 등의 이식 누락을 복원했습니다.
테이블 183개 필드를 수정했고, 정적 UI 텍스트 613개를 번역·정리했습니다.
기존 ID의 원문 변경, 비어 있던 던전 설명과 2.8.1 변경 기록도 반영했습니다.
검사한 번역 테이블과 정적 UI에서 미해결 번역 대상 영문/빈 번역은 0개입니다.
HP·ED1·단축키·수량/시간 단위·수식·브랜드·후원자 이름은 보존 목록에 기록했습니다.
품계 해금 전 용어 숨김 기능은 포함되어 있지 않습니다.

설치
1. 게임을 완전히 종료합니다.
2. Steam > Your Chronicle > 관리 > 로컬 파일 보기로 설치 폴더를 엽니다.
3. ZIP을 별도 폴더에 압축 해제합니다.
4. PowerShell에서 다음 명령을 실행합니다. 경로는 실제 경로로 수정하세요.
   powershell -NoProfile -ExecutionPolicy Bypass -File ".\Install.ps1" -GamePath "C:\Program Files (x86)\Steam\steamapps\common\YourChronicle"
   Program Files 권한 오류가 발생하면 PowerShell을 관리자 권한으로 여세요.
5. 설치 완료 후 게임을 실행합니다. 필요하면 게임의 언어 설정에서 한국어를 선택합니다.

설치기는 원본/r1/r2/r3의 해시를 검사한 뒤 변경 자산 5개만 교체합니다.
검사 실패 시 Steam 무결성 검사로 원본을 복원한 뒤 다시 시도하세요.
변하지 않은 .resS 파일 3개는 설치된 게임 파일을 사용합니다.
저장 데이터와 게임 실행 파일은 수정하지 않습니다.
직접 설치하려면 정확히 지원 버전인지 확인한 뒤 ZIP의 YourChronicle_Data를
게임 폴더에 병합하여 파일 5개를 덮어쓸 수도 있습니다.

제거/복구
Steam > 속성 > 설치된 파일 > 게임 파일 무결성 검사를 실행합니다.
게임 업데이트 후에는 해당 버전용 패치를 기다리세요.

검증 범위
74개 번역 테이블의 행 구조 및 번역 외 데이터 보존 확인.
한글 글리프 커버리지, 폰트 참조, 정적 UI, 파티 레이아웃 검증 통과.
신규 번역의 플레이스홀더·강조 태그 보존 및 기존 번역 셀 유지 검증.
13,690개 원본 필드 매칭 대조 및 변경 원문 17개 수동 검토.
아버지 대화 10단계와 로렘 대화 17단계, 매칭 회귀 검사 4종 통과.
대사 대조표 188개와 추가 용어집·번역 지침·전수 검사 보고서를 translation-reference에 포함했습니다.
실제 게임 실행 및 화면 테스트는 배포 준비 시점에 아직 수행하지 않았습니다.

출처와 권리 고지는 NOTICE.txt 및 Pretendard-OFL.txt를 참고하세요.
