# 전체 텍스트 용어 감사

대상: `translation_workbook.apply-ko.csv` 15,050행 전체. 이름·라벨뿐 아니라 설명·도움말·공지·전투 로그까지 검사했다.

- 규칙 발견 행: 330행
- 규칙이 잡은 실제 문자열 발생 수: 392회
- 전체 혼합 문자 행: 475행 (HP/EXP/DLC/태그 등 정상 표기 포함)

## 판정

- 명백한 오탈자·잔류 후보: 18회
- 표기 통일 후보: 174회
- 문맥 검토 후보: 200회

## 규칙별 발생 수

- `context` `드래곤`: 68회
- `context` `오브`: 51회
- `context` `몬스터`: 44회
- `variant` `엘리멘탈 마스터`: 43회
- `variant` `드랍`: 26회
- `variant` `성스러운 의식`: 24회
- `variant` `트런트`: 24회
- `context` `테이머`: 23회
- `variant` `암흑 의식`: 9회
- `context` `구슬`: 8회
- `variant` `울프`: 8회
- `residue` `シグルズと話す`: 5회
- `variant` `오리할콘`: 5회
- `residue` `와이즈그ローブ`: 5회
- `variant` `리서치`: 4회
- `variant` `정령 신전`: 4회
- `variant` `트랜트`: 4회
- `variant` `리저드`: 3회
- `context` `소서러`: 3회
- `variant` `아스트랄계`: 3회
- `variant` `큐 슬롯`: 3회
- `context` `프리스트`: 3회
- `residue` `瘴氣`: 2회
- `variant` `머드 울프`: 2회
- `variant` `화이트 울프`: 2회
- `residue` `エギルと話す`: 1회
- `residue` `來世`: 1회
- `residue` `守護者`: 1회
- `residue` `瘴氣(장기)`: 1회
- `variant` `그리디 비스트`: 1회
- `typo` `노르n`: 1회
- `variant` `레서 와이번`: 1회
- `variant` `레이지 고블린`: 1회
- `variant` `리저드맨`: 1회
- `variant` `섀도 비스트`: 1회
- `variant` `섀도우 비스트`: 1회
- `typo` `아동료`: 1회
- `variant` `와이버른`: 1회
- `variant` `울프 바이트`: 1회
- `variant` `울프 클로`: 1회
- `variant` `정령의 신전`: 1회

이번 감사는 자동 치환하지 않았다. `typo/residue`는 우선 수정 후보이고, `variant/context`는 원문·field·게임 화면을 확인한 뒤 적용해야 한다.
