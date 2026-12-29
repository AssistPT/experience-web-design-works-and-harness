param(
  [string]$BlenderExe = 'C:\Users\SOPORTE-IT\Documents\strata-tools\blender-4.5\blender.exe',
  [int]$Samples = 20,
  [int]$BakeSize = 1024
)

$ErrorActionPreference = 'Stop'
$labRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$outDir = Join-Path $labRoot 'refinement\strata\dcc\umbral-veta-r1'
$scriptPy = Join-Path $PSScriptRoot 'strata.py'

if (-not (Test-Path $BlenderExe)) {
  throw "Blender not found at $BlenderExe"
}

Write-Host "[build-strata] Running Blender 4.5 LTS headless..."
& $BlenderExe --background --factory-startup --python-exit-code 1 --python $scriptPy -- --out $outDir --samples $Samples --bake-size $BakeSize
if ($LASTEXITCODE -ne 0) {
  throw "Blender strata.py failed with exit code $LASTEXITCODE"
}

$rawGlb = Join-Path $outDir 'export\umbral-veta-raw.glb'
$optGlb = Join-Path $outDir 'export\umbral-veta-opt.glb'

Write-Host "[build-strata] Optimizing GLB via gltf-transform (Meshopt)..."
Push-Location $labRoot
try {
  npx gltf-transform meshopt $rawGlb $optGlb --level medium
  if ($LASTEXITCODE -ne 0) {
    throw "gltf-transform meshopt failed with exit code $LASTEXITCODE"
  }
  npx gltf-transform inspect $optGlb
} finally {
  Pop-Location
}

$rawBytes = (Get-Item $rawGlb).Length
$optBytes = (Get-Item $optGlb).Length
$optHash = (Get-FileHash $optGlb -Algorithm SHA256).Hash.ToLower()
Write-Host "[build-strata] Raw GLB: $rawBytes bytes | Opt GLB: $optBytes bytes | SHA256: $optHash"
