param([ValidatePattern('^\d+\.\d+\.\d+$')][string]$Version='0.2.7')
$ErrorActionPreference='Stop'
$repo=Split-Path $PSScriptRoot -Parent
$dist=Join-Path $PSScriptRoot 'dist'
$source=Join-Path $dist '한국어패치기.exe'
if((Get-Item -LiteralPath $source).VersionInfo.FileVersion -ne ($Version+'.0')){throw 'Executable version differs from requested release'}
$verification=Get-Content -LiteralPath (Join-Path $repo 'work/translation/speech_register_2026-12-21/application_result.json') -Raw -Encoding UTF8 | ConvertFrom-Json
if(-not $verification.applied_to_game -or -not $verification.applied_to_workbook){throw 'Speech-register application has not been verified'}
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

이번 변경: 주교와 인물별 말투 검수안 155개 대사를 반영했습니다.
주교의 입니다·합니다체와 직접 인용문·화자 전환을 구분했습니다.
이전 버전의 아이템 이름 통일·미번역 보완 기능도 포함합니다.
상세 내용은 변경이력.md, 대사_변경내역.csv, 원장_변경내역.csv를 참고해 주세요.

다운로드 및 소스: https://github.com/Aca7/your-chronicle-lspatch/releases/tag/korean-patcher-v$Version
원본 번역·도구: gilsek/your-chronicle-lspatch
Windows 호환·추가 번역 및 패치기: Aca7
라이선스는 NOTICE.txt와 Pretendard-LICENSE.txt 및 EXE의 출처·라이선스에 있습니다.
"@
[IO.File]::WriteAllText((Join-Path $package '사용법.txt'),$readme,$utf8)
$speechRoot=Join-Path $repo 'work/translation/speech_register_2026-12-21'
$changelog=Get-Content -LiteralPath (Join-Path $speechRoot '적용결과.md') -Raw -Encoding UTF8
$sourceBase='https://github.com/Aca7/your-chronicle-lspatch/blob/korean-patcher-v'+$Version+'/work/translation/speech_register_2026-12-21/'
$changelog=[regex]::Replace($changelog,'\]\((?!https?://|#)([^)]+)\)',{param($match) ']('+$sourceBase+$match.Groups[1].Value+')'})
[IO.File]::WriteAllText((Join-Path $package '변경이력.md'),$changelog,$utf8)
Copy-Item -LiteralPath (Join-Path $speechRoot 'applied_repairs.csv') -Destination (Join-Path $package '대사_변경내역.csv')
Copy-Item -LiteralPath (Join-Path $speechRoot 'workbook_changes.csv') -Destination (Join-Path $package '원장_변경내역.csv')
Copy-Item -LiteralPath (Join-Path $repo 'work/translation/item_name_decisions_2026-12-18/translation_decisions.csv') -Destination (Join-Path $package '이전_아이템명_변경내역.csv')
Copy-Item -LiteralPath (Join-Path $repo 'work/translation/current_ko_review.csv') -Destination (Join-Path $package '누적_번역_검토.csv')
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
# 한국어패치기 v$Version — 대사 말투 검수

[패치기 ZIP 다운로드](https://github.com/Aca7/your-chronicle-lspatch/releases/download/korean-patcher-v$Version/YourChronicle-KoreanPatcher-v$Version.zip)

게임과 Steam 업데이트가 끝난 뒤 게임을 저장하고 완전히 종료해 주세요. ZIP을 풀어 **한국어패치기.exe → 게임 폴더 확인 → 한국어패치 적용** 순서로 실행하시면 됩니다. 기존 패치기는 이번 EXE로 교체해 주세요. Windows 10/11 x64용이며 별도 Python·최신 .NET 설치는 필요하지 않습니다.

- 승인된 대사 말투 검수안 155필드를 반영했습니다.
- 주교는 입니다·합니다체로 맞추고, 직접 인용문 속 다른 인물의 말투는 보존했습니다.
- 어머니·대정령·그리폰·엠블라·시구르드·엘루이시아·마담 팻·정령왕/이오나/질투 등 묶음별 판정과 1차 검수안을 반영했습니다.
- 어머니의 설명에서 일본어에 없는 직접 인용을 제거했습니다.
- 현재 게임의 일본어·영어·기존 한국어를 재대조했으며 원문·숫자·변수·UI·폰트·비대상 객체 보존과 재적용 변경 0개를 확인했습니다.
- 주교 대사 36개·직접 인용문 3곳·묶음 문맥 304행을 검증했습니다. 이번 변경 전후 CSV를 ZIP에 포함했습니다.
- v0.2.6의 아이템 이름 53종 통일과 패치 이력·미번역 보완 및 기존 호환 기능도 포함합니다.

[변경·검증 기록](https://github.com/Aca7/your-chronicle-lspatch/blob/korean-patcher-v$Version/work/translation/speech_register_2026-12-21/적용결과.md) · [대사 변경 전후](https://github.com/Aca7/your-chronicle-lspatch/blob/korean-patcher-v$Version/work/translation/speech_register_2026-12-21/applied_repairs.csv)

파일 무결성은 첨부된 SHA256SUMS-v$Version.txt로 확인할 수 있습니다.
"@
[IO.File]::WriteAllText((Join-Path $dist ('release-v'+$Version+'.md')),$body,$utf8)
Write-Output ('PASS: package '+$expected.Count+' files; extracted bytes match; executable matches the verified v'+$Version+' build.')
Write-Output ($sums -join "`n")
