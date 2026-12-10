param([string]$AssetsToolsPath='')
$ErrorActionPreference='Stop'
$compiler=Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$lib=if($AssetsToolsPath){(Resolve-Path -LiteralPath $AssetsToolsPath).Path}else{Join-Path $env:USERPROFILE '.nuget\packages\assetstools.net\3.0.5\lib\net40\AssetsTools.NET.dll'}
if(-not(Test-Path -LiteralPath $compiler)){throw 'Windows .NET Framework C# compiler not found'}
if(-not(Test-Path -LiteralPath $lib)){throw 'Build dependency AssetsTools.NET 3.0.5 net40 not found'}
if(-not(Test-Path -LiteralPath (Join-Path $PSScriptRoot 'data.gz'))){throw 'Run export_data.py first'}
$destination=Join-Path $PSScriptRoot 'dist'
New-Item -ItemType Directory -Path $destination -Force | Out-Null
$exe=Join-Path $destination '한국어패치기.exe'
$sources=@('Program.cs','Data.cs','Csv.cs','Engine.cs','ObjectPatch.cs','LanguageRules.cs','SelfTest.cs') | ForEach-Object { Join-Path $PSScriptRoot $_ }
& $compiler /nologo /target:winexe /platform:x64 /optimize+ /debug- /utf8output /codepage:65001 /reference:System.Windows.Forms.dll /reference:System.Drawing.dll /reference:System.Core.dll /reference:$lib "/win32manifest:$PSScriptRoot\app.manifest" "/resource:$PSScriptRoot\data.gz,data.gz" "/resource:$PSScriptRoot\ui-sources.gz,ui-sources.gz" "/resource:$PSScriptRoot\..\work\translation\windows_2.8.2_additions.csv,updates.csv" "/resource:$PSScriptRoot\..\work\translation\place_names.windows_2.8.2.csv,places.csv" "/resource:$lib,AssetsTools.NET.dll" "/resource:$PSScriptRoot\NOTICE.txt,NOTICE.txt" "/resource:$PSScriptRoot\..\work\fonts\pretendard\LICENSE,Pretendard-OFL.txt" "/out:$exe" $sources
if($LASTEXITCODE -ne 0){throw 'C# compilation failed'}
Get-Item -LiteralPath $exe | Select-Object FullName,Length
