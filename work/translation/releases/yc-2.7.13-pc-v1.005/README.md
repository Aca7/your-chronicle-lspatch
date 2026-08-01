# Your Chronicle PC 스킬 값 중앙정렬 패치

기존 Steam PC 한글 패치에 추가 적용하는 증분 패치입니다.

## 적용 대상

- PC 파티 화면의 실제 `기본 스킬` 값
- PC 파티 화면의 실제 `장착 스킬` 값
- 파티/예비 슬롯의 값 컴포넌트 중앙정렬

## 설치

1. 게임을 완전히 종료합니다.
2. 기존 PC 한글 패치를 먼저 설치합니다.
3. 릴리즈 첨부파일 `your-chronicle-pc-ko-skill-center-20260801.assets`를 다음 경로에 복사해 이름을 `sharedassets1.assets`로 바꿉니다.

   ```text
   YourChronicle_Data/sharedassets1.assets
   ```

기존 `sharedassets1.assets`는 먼저 백업해 두세요.

## 재현

```sh
python3 work/tools/patch_pc_template_skill_values_center.py \
  /path/to/sharedassets1.assets \
  /path/to/output/sharedassets1.assets
```
