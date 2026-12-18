param([string]$AssetsToolsPath='', [string]$PreserveEmbeddedResourcesFrom='')
$ErrorActionPreference='Stop'
$compiler=Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$lib=if($AssetsToolsPath){(Resolve-Path -LiteralPath $AssetsToolsPath).Path}else{Join-Path $env:USERPROFILE '.nuget\packages\assetstools.net\3.0.5\lib\net40\AssetsTools.NET.dll'}
if(-not(Test-Path -LiteralPath $compiler)){throw 'Windows .NET Framework C# compiler not found'}
if(-not(Test-Path -LiteralPath $lib)){throw 'Build dependency AssetsTools.NET 3.0.5 net40 not found'}
if(-not(Test-Path -LiteralPath (Join-Path $PSScriptRoot 'data.gz'))){throw 'Run export_data.py first'}
$destination=Join-Path $PSScriptRoot 'dist'
New-Item -ItemType Directory -Path $destination -Force | Out-Null
$exe=Join-Path $destination '한국어패치기.exe'
$icon=Join-Path $PSScriptRoot 'YourChronicle.ico'
if(-not(Test-Path -LiteralPath $icon)){throw 'Run extract_game_icon.ps1 first'}
$resourceFiles=@{
    'data.gz'=(Join-Path $PSScriptRoot 'data.gz')
    'ui-sources.gz'=(Join-Path $PSScriptRoot 'ui-sources.gz')
    'font-pointers.csv'=(Join-Path $PSScriptRoot 'font-pointers.csv')
    'updates.csv'=(Join-Path $PSScriptRoot '../work/translation/windows_2.8.2_additions.csv')
    'ja-repairs.csv'=(Join-Path $PSScriptRoot '../work/translation/japanese_help_term_repairs.csv')
    'current-review.csv'=(Join-Path $PSScriptRoot '../work/translation/current_ko_review.csv')
    'static-review.csv'=(Join-Path $PSScriptRoot '../work/translation/untranslated_2026-12-18/static_repairs_review.csv')
    'places.csv'=(Join-Path $PSScriptRoot '../work/translation/place_names.windows_2.8.2.csv')
    'AssetsTools.NET.dll'=$lib
    'NOTICE.txt'=(Join-Path $PSScriptRoot 'NOTICE.txt')
    'Pretendard-OFL.txt'=(Join-Path $PSScriptRoot '../work/fonts/pretendard/LICENSE')
}
if($PreserveEmbeddedResourcesFrom){
    # Icon-only builds retain the installed payload, not the unbuilt CSV edits.
    $previous=[Reflection.Assembly]::Load([IO.File]::ReadAllBytes((Resolve-Path -LiteralPath $PreserveEmbeddedResourcesFrom).Path))
    $inputFolder=Join-Path $destination ('icon-resources-'+[Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $inputFolder | Out-Null
    foreach($name in @($resourceFiles.Keys)){
        $stream=$previous.GetManifestResourceStream($name)
        if(-not $stream){throw "Previous executable is missing $name"}
        $memory=New-Object IO.MemoryStream
        $stream.CopyTo($memory);$stream.Dispose()
        $file=Join-Path $inputFolder $name
        [IO.File]::WriteAllBytes($file,$memory.ToArray());$memory.Dispose()
        $resourceFiles[$name]=$file
    }
}
$resourceFiles['YourChronicle.ico']=$icon
$resources=@($resourceFiles.GetEnumerator() | Sort-Object Key | ForEach-Object { '/resource:'+ $_.Value +','+ $_.Key })
$sources=@('Program.cs','Data.cs','Csv.cs','Engine.cs','ObjectPatch.cs','LanguageRules.cs','SelfTest.cs') | ForEach-Object { Join-Path $PSScriptRoot $_ }
& $compiler /nologo /target:winexe /platform:x64 /optimize+ /debug- /utf8output /codepage:65001 /reference:System.Windows.Forms.dll /reference:System.Drawing.dll /reference:System.Core.dll /reference:$lib "/win32manifest:$PSScriptRoot\app.manifest" "/win32icon:$icon" $resources "/out:$exe" $sources
if($LASTEXITCODE -ne 0){throw 'C# compilation failed'}
Get-Item -LiteralPath $exe | Select-Object FullName,Length
