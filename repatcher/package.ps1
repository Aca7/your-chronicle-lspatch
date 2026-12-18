param([ValidatePattern('^\d+\.\d+\.\d+$')][string]$Version='0.2.6')
$ErrorActionPreference='Stop'
$repo=Split-Path $PSScriptRoot -Parent
$dist=Join-Path $PSScriptRoot 'dist'
$source=Join-Path $dist '한국어패치기.exe'
if((Get-Item -LiteralPath $source).VersionInfo.FileVersion -ne ($Version+'.0')){throw 'Executable version differs from requested release'}
$verification=Get-Content -LiteralPath (Join-Path $repo 'work/translation/untranslated_2026-12-18/installation.json') -Raw -Encoding UTF8 | ConvertFrom-Json
if($verification.patcher_version -ne $Version -or (Get-FileHash -LiteralPath $source).Hash.ToLowerInvariant() -ne $verification.patcher_sha256){throw 'Executable does not match the verified installation'}
$package=Join-Path $dist ('package-v'+$Version)
if(Test-Path -LiteralPath $package){throw 'Package folder exists; preserve the previous package and verify it before recreating'}
New-Item -ItemType Directory -Path $package | Out-Null
Copy-Item -LiteralPath $source -Destination (Join-Path $package '한국어패치기.exe')
$utf8=[Text.UTF8Encoding]::new($false)
$readme=@"
Your Chronicle 한국어패치기 v$Version

Windows 10/11 x64용입니다. 별도 Python 또는 .NET 최신 버전 설치는 필요하지 않습니다.

사용법
1. Steam 업데이트가 끝난 뒤 게임을 저장하고 완전히 종료합니다.
2. 한국어패치기.exe를 실행하고 YourChronicle.exe가 있는 게임 폴더를 확인합니다.
3. 한국어패치 적용을 누른 뒤 완료되면 게임을 실행합니다.

기존 패치기를 사용 중이시면 이번 EXE로 교체하고 다시 적용해 주세요.
복구가 필요하면 Steam의 게임 파일 무결성 검사를 사용합니다.

이번 변경: 아이템 이름 53종 통일, 2.8.3·2.8.4 패치 이력과 누락 설명 번역.
번역표 165필드와 고정 UI 4곳을 수정했습니다.
상세 내용은 변경이력.md, 아이템명_변경내역.csv, 번역_변경내역.csv를 참고해 주세요.

다운로드 및 소스: https://github.com/Aca7/your-chronicle-lspatch/releases/tag/korean-patcher-v$Version
원본 번역·도구: gilsek/your-chronicle-lspatch
Windows 호환·추가 번역 및 패치기: Aca7
라이선스는 NOTICE.txt와 Pretendard-LICENSE.txt 및 EXE의 출처·라이선스에 있습니다.
"@
[IO.File]::WriteAllText((Join-Path $package '사용법.txt'),$readme,$utf8)
$changelog=Get-Content -LiteralPath (Join-Path $repo 'docs/TRANSLATION_UPDATE_2026-12-18.md') -Raw -Encoding UTF8
$changelog=$changelog.Replace('](../',('](https://github.com/Aca7/your-chronicle-lspatch/blob/korean-patcher-v'+$Version+'/'))
[IO.File]::WriteAllText((Join-Path $package '변경이력.md'),$changelog,$utf8)
Copy-Item -LiteralPath (Join-Path $repo 'work/translation/item_name_decisions_2026-12-18/translation_decisions.csv') -Destination (Join-Path $package '아이템명_변경내역.csv')
Copy-Item -LiteralPath (Join-Path $repo 'work/translation/current_ko_review.csv') -Destination (Join-Path $package '번역_변경내역.csv')
Copy-Item -LiteralPath (Join-Path $repo 'work/translation/untranslated_2026-12-18/static_repairs_review.csv') -Destination (Join-Path $package 'UI_변경내역.csv')
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'NOTICE.txt') -Destination (Join-Path $package 'NOTICE.txt')
Copy-Item -LiteralPath (Join-Path $repo 'work/fonts/pretendard/LICENSE') -Destination (Join-Path $package 'Pretendard-LICENSE.txt')
$binary=Join-Path $dist ('YourChronicle-KoreanPatcher-v'+$Version+'.exe')
$zip=Join-Path $dist ('YourChronicle-KoreanPatcher-v'+$Version+'.zip')
Copy-Item -LiteralPath $source -Destination $binary
if(Test-Path -LiteralPath $zip){throw 'Release ZIP exists; refusing to overwrite'}
Compress-Archive -LiteralPath @((Get-ChildItem -LiteralPath $package -File).FullName) -DestinationPath $zip -CompressionLevel Optimal
$check=Join-Path $dist ('verify-package-v'+$Version)
if(Test-Path -LiteralPath $check){throw 'Package verification folder already exists'}
Expand-Archive -LiteralPath $zip -DestinationPath $check
$expected=@(Get-ChildItem -LiteralPath $package -File)
$actual=@(Get-ChildItem -LiteralPath $check -File)
if($expected.Count -ne $actual.Count){throw 'Release archive file count mismatch'}
foreach($file in $expected){
    if((Get-FileHash -LiteralPath $file.FullName).Hash -ne (Get-FileHash -LiteralPath (Join-Path $check $file.Name)).Hash){throw ('Release archive digest mismatch: '+$file.Name)}
}
$sums=@($binary,$zip) | ForEach-Object { (Get-FileHash -LiteralPath $_).Hash.ToLowerInvariant()+'  '+[IO.Path]::GetFileName($_) }
[IO.File]::WriteAllText((Join-Path $dist ('SHA256SUMS-v'+$Version+'.txt')),($sums -join "`n")+"`n",$utf8)
$body=@"
# 한국어패치기 v$Version — 아이템 명칭 통일·미번역 보완

[패치기 ZIP 다운로드](https://github.com/Aca7/your-chronicle-lspatch/releases/download/korean-patcher-v$Version/YourChronicle-KoreanPatcher-v$Version.zip)

게임과 Steam 업데이트가 끝난 뒤 게임을 저장하고 완전히 종료해 주세요. ZIP을 풀어 **한국어패치기.exe → 게임 폴더 확인 → 한국어패치 적용** 순서로 실행하시면 됩니다. 기존 패치기는 이번 EXE로 교체해 주세요. Windows 10/11 x64용이며 별도 Python·최신 .NET 설치는 필요하지 않습니다.

- 사용자 확정 아이템 이름 53종을 제작법·판매·최대치·퀘스트·설명·대사에서 통일했습니다.
- 수상한 고기·고기 파티·신의 비탄은 유지하며, 디저트 파티·재벌 훈제 생선·암석 스튜·암석 캔디·동/은/금 상자를 적용했습니다.
- 2.8.3·2.8.4 패치 이력과 옵션·상호작용의 미번역을 수정했습니다.
- 오프라인 보너스 설명·계산 예시와 단축키 슬롯 설명의 누락 내용을 보완했습니다.
- 전체 변경은 번역표 165필드와 고정 UI 4곳입니다. 변경 전후 CSV를 ZIP에 포함했습니다.
- 현재 설치본 적용, 원문·수치·변수·비대상 객체 보존, 재적용 무변경을 검증했습니다. 모의 상·하위 버전의 스크립트·폰트·참조 재배치와 UI 추가 필드 보존도 검사했습니다.

[변경·검증 기록](https://github.com/Aca7/your-chronicle-lspatch/blob/korean-patcher-v$Version/docs/TRANSLATION_UPDATE_2026-12-18.md) · [아이템 변경 전후](https://github.com/Aca7/your-chronicle-lspatch/blob/korean-patcher-v$Version/work/translation/item_name_decisions_2026-12-18/변경이력_검토대장.md)

파일 무결성은 첨부된 SHA256SUMS-v$Version.txt로 확인할 수 있습니다.
"@
[IO.File]::WriteAllText((Join-Path $dist ('release-v'+$Version+'.md')),$body,$utf8)
Write-Output ('PASS: package '+$expected.Count+' files; extracted bytes match; executable matches the verified v'+$Version+' build.')
Write-Output ($sums -join "`n")
