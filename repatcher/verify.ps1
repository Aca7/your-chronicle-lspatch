param([string]$GamePath='')
$ErrorActionPreference='Stop'
$exe=Join-Path $PSScriptRoot 'dist/한국어패치기.exe'
$game=if($GamePath){(Resolve-Path -LiteralPath $GamePath).Path}else{Split-Path (Split-Path $PSScriptRoot -Parent) -Parent}
$original=Join-Path $game 'YourChronicle_Data'
$test=Join-Path $PSScriptRoot ('test-verify-'+[Guid]::NewGuid().ToString('N'))
$fixture=Join-Path $test 'game'
$data=Join-Path $fixture 'YourChronicle_Data'
$names=@('resources.assets','sharedassets0.assets','sharedassets1.assets','level0','level1','globalgamemanagers.assets')
$hashes=@{}
foreach($name in $names){$hashes[$name]=(Get-FileHash -LiteralPath (Join-Path $original $name)).Hash}
New-Item -ItemType Directory -Path $data -Force | Out-Null
foreach($name in $names){Copy-Item -LiteralPath (Join-Path $original $name) -Destination (Join-Path $data $name)}
[IO.File]::WriteAllBytes((Join-Path $fixture 'YourChronicle.exe'),[byte[]]@())
function Invoke-Repatcher([string[]]$Arguments,[string]$Report,[int]$Expected=0){
    $quoted=@($Arguments | ForEach-Object {'"'+$_+'"'})
    $quoted+=@('--report','"'+$Report+'"')
    $p=Start-Process -FilePath $exe -ArgumentList $quoted -Wait -PassThru -WindowStyle Hidden
    if($p.ExitCode -ne $Expected){throw "Unexpected exit $($p.ExitCode): $(Get-Content -LiteralPath $Report -Raw)"}
    Get-Content -LiteralPath $Report -Raw
}
Invoke-Repatcher @('--self-test') (Join-Path $test 'self-test.txt')
Invoke-Repatcher @('--apply',$fixture) (Join-Path $test 'first.txt')
$first=@{};foreach($name in $names){$first[$name]=(Get-FileHash -LiteralPath (Join-Path $data $name)).Hash}
Invoke-Repatcher @('--apply',$fixture) (Join-Path $test 'second.txt')
foreach($name in $names){if((Get-FileHash -LiteralPath (Join-Path $data $name)).Hash -ne $first[$name]){throw "Second application modified $name"}}
if((Get-Content -LiteralPath (Join-Path $test 'second.txt') -Raw) -notmatch '교체할 파일 0개'){throw 'Second application is not a no-op'}
foreach($name in $names){if((Get-FileHash -LiteralPath (Join-Path $original $name)).Hash -ne $hashes[$name]){throw "Original game file changed: $name"}}
if(@(Get-ChildItem -LiteralPath $data -Directory -Filter '.yc-repatch-*').Count -ne 0){throw 'Temporary staging directory was left behind'}
"PASS: real replacement in isolated fixture; repeat is a no-op for all files; original game hashes unchanged"
"Fixture: $fixture"
