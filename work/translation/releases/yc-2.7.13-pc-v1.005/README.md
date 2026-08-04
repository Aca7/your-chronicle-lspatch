# Your Chronicle Steam PC 전체 한글 모드

기존 설치 여부와 관계없이 전체 ZIP 하나로 적용하는 PC 모드입니다.

증분 파일만 필요한 기존 사용자는 아래의 `sharedassets1.assets` 패치를 선택적으로 사용할 수 있습니다.

## 전체 모드 설치

1. 게임과 Steam에서 실행 중인 `YourChronicle`을 완전히 종료합니다.
2. [전체 PC 모드 ZIP](https://github.com/gilsek/your-chronicle-lspatch/releases/tag/pc-ko-20260801)을 내려받습니다.
3. 원본 `YourChronicle_Data` 파일을 백업합니다.
4. ZIP을 게임 실행 파일이 있는 폴더에 그대로 풉니다.

ZIP에는 다음 8개 파일이 들어 있습니다. `.resS` 사이드카 파일도 반드시 함께 덮어써야 합니다.

```text
YourChronicle_Data/resources.assets
YourChronicle_Data/sharedassets0.assets
YourChronicle_Data/sharedassets1.assets
YourChronicle_Data/level0
YourChronicle_Data/level1
YourChronicle_Data/resources.assets.resS
YourChronicle_Data/sharedassets0.assets.resS
YourChronicle_Data/sharedassets1.assets.resS
```

## 수정 내용

- PC 전체 UI 한국어 번역
- 파티 화면의 실제 `기본 스킬` 값 중앙정렬
- 파티 화면의 실제 `장착 스킬` 값 중앙정렬
- 예비 슬롯의 기본/장착 스킬 값 중앙정렬
- PC 파티/status UI의 번역 및 레이아웃 보정

PC와 모바일은 서로 다른 UI 프리팹을 사용하므로, 중앙정렬은 PC 전용 `Template` 컴포넌트에 적용했습니다.

## 증분 패치 설치

전체 모드를 이미 설치한 사용자는 릴리즈의 `your-chronicle-pc-ko-skill-center-20260801.assets`를 내려받아 `sharedassets1.assets`로 이름을 바꾼 뒤 다음 경로에 덮어쓸 수 있습니다.

```text
YourChronicle_Data/sharedassets1.assets
```

기존 파일은 먼저 백업하세요.

## 재현

```sh
python3 work/tools/patch_pc_template_skill_values_center.py \
  /path/to/sharedassets1.assets \
  /path/to/output/sharedassets1.assets
```
