param(
  [string]$BlenderExe = 'C:\Users\SOPORTE-IT\Documents\strata-tools\blender-4.5\blender.exe',
  [switch]$ReuseBake
)
$ErrorActionPreference = 'Stop'
$lab = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
Push-Location $lab
try {
  $export = 'refinement/strata/dcc/umbral-veta-r1.5/export'
  if (-not $ReuseBake) {
    & $BlenderExe -b --factory-startup --python-exit-code 1 --python scripts/assets/strata-r1.5.py
    if ($LASTEXITCODE) { throw 'Blender failed' }
  }
  $cli = './node_modules/.bin/gltf-transform.cmd'
  $raw = "$export/umbral-veta-r1.5-raw.glb"
  $packed = "$export/umbral-veta-r1.5-packed.glb"
  $opt = "$export/umbral-veta-r1.5-opt.glb"
  node scripts/assets/pack-strata-r1.5.mjs $raw $packed
  if ($LASTEXITCODE) { throw 'Texture compression failed' }
  & $cli meshopt $packed $opt --level medium
  if ($LASTEXITCODE) { throw 'Meshopt failed' }
  & $cli validate $opt
  if ($LASTEXITCODE) { throw 'Validation failed' }
  node scripts/assets/verify-strata-r1.5.mjs
  if ($LASTEXITCODE) { throw 'WebGL2 checks failed' }
  node scripts/assets/manifest-strata-r1.5.mjs
  if ($LASTEXITCODE) { throw 'Manifest failed' }
  node ../../harness/v1.6/scripts/delivery-gate.mjs progress refinement/strata/delivery-dcc-r1.5.json
  if ($LASTEXITCODE) { throw 'Progress gate failed' }
  npm run build
  if ($LASTEXITCODE) { throw 'Vite build failed' }
} finally {
  Pop-Location
}
