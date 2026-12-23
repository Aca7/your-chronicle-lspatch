param([ValidatePattern('^\d+\.\d+\.\d+$')][string]$Version='0.2.8')
$ErrorActionPreference='Stop'
$repo=Split-Path $PSScriptRoot -Parent
$dist=Join-Path $PSScriptRoot 'dist'
$source=Join-Path $dist '한국어패치기.exe'
if((Get-Item -LiteralPath $source).VersionInfo.FileVersion -ne ($Version+'.0')){throw 'Executable version differs from requested release'}
$symbolRoot=Join-Path $repo 'work/translation/ui_symbols_2026-12-23'
$verification=Get-Content -LiteralPath (Join-Path $symbolRoot 'verification.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$localFix=Get-Content -LiteralPath (Join-Path $symbolRoot 'local_fix.json') -Raw -Encoding UTF8 | ConvertFrom-Json
if(-not $verification.passed -or $verification.pause_labels_preserved -ne 6 -or $verification.drag_handles_preserved -ne 8 -or -not $verification.button_and_event_components_unchanged -or -not $verification.other_objects_identical_to_v027 -or -not $verification.translated_tables_identical_to_v027 -or -not $verification.restored_originals_unchanged -or $localFix.repeat_changes -ne 0){throw 'UI control-symbol regression has not been verified'}
if($localFix.local_patcher_version -ne $Version -or (Get-FileHash -LiteralPath $source).Hash.ToLowerInvariant() -ne $localFix.root_exe_sha256){throw 'Executable does not match the verified local build'}
$package=Join-Path $dist ('package-v'+$Version)
if(Test-Path -LiteralPath $package){throw 'Package folder exists; preserve the previous package and verify it before recreating'}
New-Item -ItemType Directory -Path $package | Out-Null
Copy-Item -LiteralPath $source -Destination (Join-Path $package '한국어패치기.exe')
$utf8=[Text.UTF8Encoding]::new($false)
$readme=@"
Your Chronicle 한국어패치기 v$Version

Windows 10/11 x64용입니다. 별도 Python 또는 .NET 최신 버전 설치는 필요하지 않습니다.

사용법
1. Steam 업데이트가 끝난 뒤 게임을 저장하고 완전히 종료합니다. 이전 패치로 일시정지·드래그 표시가 사라졌다면 Steam 게임 파일 무결성 검사로 원본을 먼저 복구합니다.
2. 한국어패치기.exe를 실행하고 YourChronicle.exe가 있는 게임 폴더를 확인합니다.
3. 한국어패치 적용을 누른 뒤 완료되면 게임을 실행합니다.

기존 패치기를 사용 중이시면 이번 EXE로 교체하고 다시 적용해 주세요.
복구가 필요하면 Steam의 게임 파일 무결성 검사를 사용합니다.

이번 변경: 일시정지 표시 6곳과 드래그 핸들 8곳이 비워지는 오류를 수정했습니다.
기호 14곳의 원본 컴포넌트 보존과 재적용 변경 0개를 검증했습니다.
이미 비워진 표시는 원본 복구 없이 되살아나지 않습니다.
이전 버전의 대사 검수·아이템 이름 통일·미번역 보완도 포함합니다.
상세 내용은 변경이력.md와 버튼기호_변경내역.csv를 참고해 주세요.

다운로드 및 소스: https://github.com/Aca7/your-chronicle-lspatch/releases/tag/korean-patcher-v$Version
원본 번역·도구: gilsek/your-chronicle-lspatch
Windows 호환·추가 번역 및 패치기: Aca7
라이선스는 NOTICE.txt와 Pretendard-LICENSE.txt 및 EXE의 출처·라이선스에 있습니다.
"@
[IO.File]::WriteAllText((Join-Path $package '사용법.txt'),$readme,$utf8)
$speechRoot=Join-Path $repo 'work/translation/speech_register_2026-12-21'
$changelog=Get-Content -LiteralPath (Join-Path $repo 'docs/UI_CONTROL_SYMBOLS_2026-12-23.md') -Raw -Encoding UTF8
$sourceBase='https://github.com/Aca7/your-chronicle-lspatch/blob/korean-patcher-v'+$Version+'/docs/'
$changelog=[regex]::Replace($changelog,'\]\((?!https?://|#)([^)]+)\)',{param($match) ']('+$sourceBase+$match.Groups[1].Value+')'})
[IO.File]::WriteAllText((Join-Path $package '변경이력.md'),$changelog,$utf8)
$verification.controls | Select-Object asset,path_id,object,original,published,fixed | Export-Csv -LiteralPath (Join-Path $package '버튼기호_변경내역.csv') -NoTypeInformation -Encoding UTF8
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
# 한국어패치기 v$Version — 버튼 기호 보존

[패치기 ZIP 다운로드](https://github.com/Aca7/your-chronicle-lspatch/releases/download/korean-patcher-v$Version/YourChronicle-KoreanPatcher-v$Version.zip)

**이전 패치로 일시정지·드래그 표시가 사라졌다면 Steam 게임 파일 무결성 검사로 원본을 복구한 뒤 v${Version}을 적용해 주세요.** 이미 빈 문자열로 바뀐 표시는 패치기 교체만으로 복구되지 않습니다.

게임과 Steam 업데이트가 끝난 뒤 게임을 저장하고 완전히 종료해 주세요. ZIP을 풀어 **한국어패치기.exe → 게임 폴더 확인 → 한국어패치 적용** 순서로 실행하시면 됩니다. 기존 패치기는 이번 EXE로 교체해 주세요. Windows 10/11 x64용이며 별도 Python·최신 .NET 설치는 필요하지 않습니다.

- 일시정지 표시 6곳과 파티·목록 드래그 핸들 8곳이 비워지는 오류를 수정했습니다.
- 버튼 기호 14곳의 전체 컴포넌트 바이트가 원본과 일치합니다. 버튼·이벤트·계층·배치 컴포넌트도 원본과 동일합니다.
- 그 외 객체·폰트·번역표는 v0.2.7 적용본과 동일하며, 수정본 재적용 시 변경은 0개입니다.
- v0.2.7의 대사 155필드 검수와 v0.2.6의 아이템 이름 53종 통일·미번역 보완도 포함합니다.
- ZIP에 버튼 기호 14곳의 변경 전후 CSV와 기존 번역 변경 기록을 포함했습니다.
- 복구된 설치 원본은 변경하지 않고 별도 출력본으로 검증했습니다. 이번 수정의 실행 화면 육안 검증은 수행하지 않았습니다.

[원인·검증 기록](https://github.com/Aca7/your-chronicle-lspatch/blob/korean-patcher-v$Version/docs/UI_CONTROL_SYMBOLS_2026-12-23.md) · [14개 위치와 검증 결과](https://github.com/Aca7/your-chronicle-lspatch/blob/korean-patcher-v$Version/work/translation/ui_symbols_2026-12-23/verification.json)

파일 무결성은 첨부된 SHA256SUMS-v$Version.txt로 확인할 수 있습니다.
"@
[IO.File]::WriteAllText((Join-Path $dist ('release-v'+$Version+'.md')),$body,$utf8)
Write-Output ('PASS: package '+$expected.Count+' files; extracted bytes match; executable matches the verified v'+$Version+' build.')
Write-Output ($sums -join "`n")
