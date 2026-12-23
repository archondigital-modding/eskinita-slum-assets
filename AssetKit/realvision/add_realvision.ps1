# Makes a second copy of the houses with RealVision's stains, rust and graffiti, from the player's own copy of the pack.
# Started by "Add RealVision.bat". Changes nothing in Assets, and nothing in the pack.
param([string]$Pack = "")
$ErrorActionPreference = "Stop"
$PackId = "118183"   # RealVision Decals on Paradox Mods
$kit = Split-Path -Parent $PSScriptRoot
$repo = Split-Path -Parent $kit

function Find-Ground([string]$folder) {
    if (-not $folder -or -not (Test-Path -LiteralPath $folder -PathType Container)) { return $null }
    foreach ($try in @((Join-Path $folder "CustomDecals\Ground"), (Join-Path $folder "Ground"), $folder)) {
        if (Test-Path -LiteralPath (Join-Path $try "Graff - 05\_BaseColorMap.png") -PathType Leaf) { return $try }
    }
    return $null
}

try {
    $ground = Find-Ground $Pack
    if ($Pack -and -not $ground) { throw "RealVision Decals was not found in: $Pack" }
    if (-not $ground) {
        $mods = Join-Path $env:USERPROFILE "AppData\LocalLow\Colossal Order\Cities Skylines II\.cache\Mods\pdx_mods"
        if (Test-Path -LiteralPath $mods) {
            $newest = Get-ChildItem -LiteralPath $mods -Directory -Filter "${PackId}_*" | Sort-Object { [int]($_.Name -replace '^\d+_', '') } -Descending
            foreach ($version in $newest) { $ground = Find-Ground $version.FullName; if ($ground) { break } }
        }
    }
    if (-not $ground) {
        throw "RealVision Decals was not found.`nSubscribe to it on Paradox Mods and start the game once, then try again.`nOr drag the folder of the pack onto Add RealVision.bat."
    }
    Write-Host "RealVision Decals: $ground"

    $from = Join-Path $repo "Assets"
    $to = Join-Path (Join-Path $repo "With RealVision") "Assets"
    if (-not (Test-Path -LiteralPath (Join-Path $from "ESKAtlas\ESKAtlas_BaseColor.png"))) { throw "The Assets folder is missing next to Add RealVision.bat." }
    New-Item -ItemType Directory -Force -Path $to | Out-Null
    Write-Host "Copying the houses..."
    Get-ChildItem -LiteralPath $from -Force | Copy-Item -Destination $to -Recurse -Force

    Write-Host "Adding stains, rust and graffiti..."
    Add-Type -AssemblyName System.Drawing
    Add-Type -Path (Join-Path $PSScriptRoot "RealVisionLook.cs") -ReferencedAssemblies System.Drawing
    $count = [RealVisionLook]::Apply($kit, (Join-Path $to "ESKAtlas"), $ground)

    Write-Host ""
    Write-Host "Done: $count materials changed." -ForegroundColor Green
    Write-Host "In the game's asset editor, import this folder instead of Assets:"
    Write-Host "  $to"
    Write-Host "It is for your own game. Please do not publish it."
}
catch {
    Write-Host ""
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
