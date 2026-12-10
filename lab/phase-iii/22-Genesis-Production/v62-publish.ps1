$ErrorActionPreference='Stop'
$p=$PSScriptRoot;$r='C:\Users\SOPORTE IT\Documents\Creative-Harness-PhaseIII';$dst=Join-Path $r 'lab\phase-iii\22-Genesis-Production'
function artifact($rel){@{path=$rel;sha256=(Get-FileHash (Join-Path $p $rel)).Hash.ToLower()}}
$m=Get-Content "$p\v62-metrics.json" -Raw|ConvertFrom-Json
$q=Get-Content "$p\v62-image-diff.json" -Raw|ConvertFrom-Json
$prior=Get-Content "$p\v6-metrics.json" -Raw|ConvertFrom-Json
if((artifact 'genesis-opening-v5-refined.blend').sha256 -ne $m.baseline_sha256){throw 'Baseline mismatch'}
$master='genesis-opening-v5-flour-only.blend'
$d=@{
candidate='Genesis II';revision='v6.2-controlled-recovery';scope='Full V5 flour-only render and independent scanned alternative pastry crop';status='work-in-progress'
changes='Verified structural snapshot; rendered full flour-only candidate with unchanged V5 camera and lights. Independently imported CC0 3DPastry003 and rendered central crop; no purchase.'
referenceStatus='Original concept hash recorded in V5, exact reference unavailable in this session. No claim of equivalence.'
comparisonMethod='Full V5 vs flour-only 2400x450, 12 samples, same camera and lighting settings; compare per-channel absolute pixel differences left 1896 pixels vs rightmost 504 pixels; alternate pastry crop at native scale from locked camera vs matching crop of flour-only render.'
artisticReview='Flour-only is a small positive change with negligible differences outside target region. Scanned swirl looks more organic than procedural coils but is not a palmier and has 3 nonmanifold edges; keep separate, not approved for substitution. No global quality or release claim.'
limitations='Snapshot not full shader graph identity; pixel differences not perceptual quality. Flour remains coarse; no motion, WebGL or full-scene collision audit. Paid exact scans identified but not acquired. Binary masters local only.'
nextObjective='Acquire authorized exact palmier scan or capture company product photos; avoid further blind procedural spirals. Use controlled asset acceptance test and port only approved changes. Keep V5 original unchanged; flour-only preferred working candidate, not release.'
editableMaster=@{location="$p\$master";bytes=(Get-Item "$p\$master").Length;sha256=(artifact $master).sha256;availability='Local SOPORTE-IT, not backed up to Git; independent alternate master in manifest'}
evidence=@{previous=(artifact 'evidence/opening-v5-refined.png');current=(artifact 'evidence/v62-flour-full.png');comparison=(artifact 'evidence/v62-flour-full-comparison.jpg');metrics=(artifact 'v62-image-diff.json');sourceManifest=(artifact 'v62-manifest.json')}
measurements=@(
@{name='Original object changes outside allowlist';unit='objects';method='Object snapshot of V5 vs flour-only: vertex coordinates, material names, render visibility, transforms and light settings';before=0;after=0;direction='lower';tolerance=0},
@{name='Explicit flour surface agglomerates';unit='mesh components';method='V6 generation count, same agglomerate object linked into flour-only master; counts geometry not realism';before=0;after=$prior.flour_agglomerates;direction='higher';tolerance=0},
@{name='Full panorama render elapsed';unit='seconds';method='Separate Cycles 12-sample two-thread runs; timing subject to load, no causal speedup claim';before=64.68;after=$m.flour_full_seconds;direction='lower';tolerance=10}
)}
$d|ConvertTo-Json -Depth 12|Set-Content "$p\delivery-v62.json" -Encoding UTF8
@'
# V6.2 controlled recovery

Sources checked: Blendkit Palmier Cookie (Full Plan, royalty-free, photoscan, 4K); CGTrader Palmier Pastry 3D Scan ($5 listed, Royalty Free no AI); neither acquired. No paid purchase. Free CC0 ambientCG 3DPastry003 was tested as a different pastry, not relabeled palmier. The source archive hash and maps are recorded. Keep alternatives isolated. Exact reference not recovered; no release.

- https://www.blendkit.com/asset-gallery-detail/d806dd3f-cea0-4a6f-bf59-40fdacb06c4b/
- https://www.cgtrader.com/3d-models/scanned/various/palmier-pastry-3d-scan
- https://ambientcg.com/view?id=3DPastry003

V5 flour-only structural check passed. Native render and targeted pixel comparison show localized change. This is not a perceptual classifier or guarantee of artistic identity. Reject promotion of scanned substitute until product identity and topology are resolved.
'@|Set-Content "$p\V62-REVIEW.md" -Encoding UTF8
$copy=@('v62-study.py','v62-delivery.ps1','v62-publish.ps1','v62-metrics.json','v62-image-diff.json','v62-manifest.json','delivery-v62.json','V62-REVIEW.md','evidence/v62-flour-full.png','evidence/v62-flour-full-comparison.jpg','evidence/v62-pastry-crop.png','evidence/v62-pastry-comparison.jpg')
foreach($f in $copy){Copy-Item (Join-Path $p $f) (Join-Path $dst $f)}
Set-Location $r;node harness/v1.6/scripts/delivery-gate.mjs progress "$dst\delivery-v62.json";if($LASTEXITCODE -ne 0){throw 'gate failed'}
git add -- ($copy|ForEach-Object{"lab/phase-iii/22-Genesis-Production/$_"})
git commit -m "Genesis II: verify localized flour recovery and test sourced pastry alternative";if($LASTEXITCODE -ne 0){throw 'commit failed'}
git push;if($LASTEXITCODE -ne 0){throw 'push failed'}
git log -1 --oneline
