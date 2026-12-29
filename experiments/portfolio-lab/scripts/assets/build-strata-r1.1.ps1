param(
  [string]$BlenderExe = 'C:\Users\SOPORTE-IT\Documents\strata-tools\blender-4.5\blender.exe',
  [int]$Samples = 24,
  [int]$BakeSize = 1024
)

$ErrorActionPreference = 'Stop'
$labRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$repoRoot = (Resolve-Path (Join-Path $labRoot '..\..')).Path
$outDir = Join-Path $labRoot 'refinement\strata\dcc\umbral-veta-r1.1'
$scriptPy = Join-Path $PSScriptRoot 'strata-r1.1.py'
$rawGlb = Join-Path $outDir 'export\umbral-veta-r1.1-raw.glb'
$optGlb = Join-Path $outDir 'export\umbral-veta-r1.1-opt.glb'

Write-Host "[build-strata-r1.1] Running Blender 4.5.13 LTS..."
& $BlenderExe --background --factory-startup --python-exit-code 1 --python $scriptPy -- --out $outDir --samples $Samples --bake-size $BakeSize
if ($LASTEXITCODE -ne 0) { throw "Blender strata-r1.1.py failed ($LASTEXITCODE)" }

Push-Location $labRoot
try {
  Write-Host "[build-strata-r1.1] Optimizing GLB (Meshopt medium)..."
  npx gltf-transform meshopt $rawGlb $optGlb --level medium
  if ($LASTEXITCODE -ne 0) { throw "gltf-transform meshopt failed ($LASTEXITCODE)" }
  Write-Host "[build-strata-r1.1] Validating opt GLB..."
  npx gltf-transform validate $optGlb
} finally {
  Pop-Location
}

Write-Host "[build-strata-r1.1] Running Playwright parity & draw-call verification..."
node (Join-Path $PSScriptRoot 'verify-strata-r1.1.mjs')
if ($LASTEXITCODE -ne 0) { throw "verify-strata-r1.1.mjs failed ($LASTEXITCODE)" }

Push-Location $repoRoot
try {
  node harness/v1.6/scripts/delivery-gate.mjs progress experiments/portfolio-lab/refinement/strata/delivery-dcc-r1.1.json
  if ($LASTEXITCODE -ne 0) { throw "delivery-gate.mjs failed" }
  node harness/v1.6/scripts/aesthetic-gate.mjs authorize experiments/portfolio-lab/refinement/strata
  if ($LASTEXITCODE -ne 0) { throw "aesthetic-gate.mjs failed" }
} finally {
  Pop-Location
}
