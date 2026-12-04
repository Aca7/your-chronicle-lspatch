param([Parameter(Mandatory=$true)][string]$GamePath)
$ErrorActionPreference = 'Stop'
$game = (Resolve-Path -LiteralPath $GamePath).Path
if (-not (Test-Path -LiteralPath (Join-Path $game 'YourChronicle.exe'))) {
    throw 'YourChronicle.exe was not found in GamePath.'
}
if (Get-Process YourChronicle -ErrorAction SilentlyContinue) {
    throw 'Close Your Chronicle before installing.'
}
$manifest = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'build-manifest.json') -Raw | ConvertFrom-Json
$data = Join-Path $game 'YourChronicle_Data'
$changed = @('resources.assets','sharedassets0.assets','sharedassets1.assets','level0','level1')
# Validate every source and payload before writing anything.
foreach ($item in $manifest.source.clean_files.PSObject.Properties) {
    $name = $item.Name
    $installed = (Get-FileHash -LiteralPath (Join-Path $data $name) -Algorithm SHA256).Hash.ToLowerInvariant()
    $accepted=@($item.Value,$manifest.output_sha256.$name,$manifest.compatible_previous_output_sha256.$name)
    foreach($previous in $manifest.compatible_previous_outputs){ $accepted += $previous.$name }
    if ($installed -notin $accepted) {
        throw "Unsupported game files: $name. Expected Steam Windows 2.8.1 build 27079809; restore with Steam verification first."
    }
}
foreach ($name in $changed) {
    $payload = Join-Path (Join-Path $PSScriptRoot 'YourChronicle_Data') $name
    $hash = (Get-FileHash -LiteralPath $payload -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($hash -ne $manifest.output_sha256.$name) { throw "Damaged patch payload: $name" }
}
foreach ($name in $changed) {
    Copy-Item -LiteralPath (Join-Path (Join-Path $PSScriptRoot 'YourChronicle_Data') $name) -Destination (Join-Path $data $name) -Force
    $hash = (Get-FileHash -LiteralPath (Join-Path $data $name) -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($hash -ne $manifest.output_sha256.$name) { throw "Post-install verification failed: $name" }
}
Write-Host 'Installed and verified: Your Chronicle 2.8.1 Windows Korean patch r3 with field matching and translation repairs.'
