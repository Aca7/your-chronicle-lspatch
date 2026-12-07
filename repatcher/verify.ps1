$ErrorActionPreference='Stop'
$exe=Join-Path $PSScriptRoot 'dist/ChronicleRepatcher.exe'
$game=Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$original=Join-Path $game 'YourChronicle_Data'
$test=Join-Path $PSScriptRoot ('test-verify-'+[Guid]::NewGuid().ToString('N'))
$fixture=Join-Path $test 'game'
$data=Join-Path $fixture 'YourChronicle_Data'
$names=@('resources.assets','sharedassets0.assets','sharedassets1.assets','level0','level1')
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
$first=(Get-FileHash -LiteralPath (Join-Path $data 'resources.assets')).Hash
Invoke-Repatcher @('--apply',$fixture) (Join-Path $test 'second.txt')
if((Get-FileHash -LiteralPath (Join-Path $data 'resources.assets')).Hash -ne $first){throw 'Second application modified the resource'}
if((Get-Content -LiteralPath (Join-Path $test 'second.txt') -Raw) -notmatch '교체할 파일 0개'){throw 'Second application is not a no-op'}
foreach($name in $names){if((Get-FileHash -LiteralPath (Join-Path $original $name)).Hash -ne $hashes[$name]){throw "Original game file changed: $name"}}
[IO.File]::AppendAllText((Join-Path $data 'level0'),'unsupported-profile')
$rejected=Join-Path $test 'rejected'
Invoke-Repatcher @('--stage',$data,$rejected) (Join-Path $test 'rejected.txt') 1 | Out-Null
if(Test-Path -LiteralPath $rejected){throw 'Unknown profile wrote output'}
if(@(Get-ChildItem -LiteralPath $data -Directory -Filter '.yc-repatch-*').Count -ne 0){throw 'Temporary staging directory was left behind'}
"PASS: real replacement in isolated fixture; repeat is a no-op; unknown profile rejected; original game hashes unchanged"
"Fixture: $fixture"
