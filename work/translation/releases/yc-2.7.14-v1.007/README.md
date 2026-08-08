# Your Chronicle 한국어 패치 v1.007

게임 버전 `2.7.14` Mac 원본 Data를 기준으로 다시 빌드한 한글 패치입니다.

현재 배포 파일은 묘지 Michael 항목을 안정적인 `id` 기준으로 패치하고, 클라우드 데이터가 덮어쓰지 않도록 `backers` 기본 데이터 버전을 `25`로 맞춘 v1.007 재생성본입니다. 릴리스 버전 번호는 올리지 않았습니다.

## 설치

1. 게임을 종료합니다.
2. Steam의 **Your Chronicle → 관리 → 로컬 파일 보기**를 엽니다.
3. `your-chronicle-mac-ko-v1.007.zip`을 게임 폴더에 압축 해제합니다.
4. 기존 파일은 별도 백업해 둡니다.

향후 Steam 업데이트가 있으면 한패 파일이 다시 순정 파일로 교체될 수 있습니다.

## 포함 파일

- `resources.assets` 및 `.resS`
- `sharedassets0.assets` 및 `.resS`
- `sharedassets1.assets` 및 `.resS`
- `level0`
- `level1`

Mac 원본의 씬 구조를 유지하고, PC 전용 레이아웃 수정은 적용하지 않았습니다.

## 검증

- UnityPy로 5개 Unity 자산 로드 성공
- 2.7.14 버전 기록 한글화 확인
- 기존 Mac v1.006 한글 `NotoSansSC` 폰트/아틀라스 이식 및 2.7.14 스크립트 참조 보정 확인
- 전체 텍스트 패치 및 씬 고정 문구 패치 적용
- `backers` 헤더 버전 `25` 확인
- ZIP 무결성 검사 통과
