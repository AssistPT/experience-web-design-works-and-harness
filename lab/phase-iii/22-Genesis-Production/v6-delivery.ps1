$ErrorActionPreference='Stop'
$p=$PSScriptRoot
$r='C:\Users\SOPORTE IT\Documents\Creative-Harness-PhaseIII'
$dst=Join-Path $r 'lab\phase-iii\22-Genesis-Production'
Add-Type -AssemblyName System.Drawing
$a=[System.Drawing.Image]::FromFile("$p\evidence\opening-v5-refined.png")
$b=[System.Drawing.Image]::FromFile("$p\evidence\opening-v6.png")
$bmp=New-Object System.Drawing.Bitmap 2400,990
$g=[System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(25,23,21))
$font=New-Object System.Drawing.Font('Arial',24)
$g.DrawString('V5 Refined | baseline | 2400 x 450',$font,[System.Drawing.Brushes]::White,10,5)
$g.DrawImage($a,0,43,2400,450)
$g.DrawString('V6 | rejected artistic study | same camera and resolution',$font,[System.Drawing.Brushes]::White,10,499)
$g.DrawImage($b,0,540,2400,450)
$bmp.Save("$p\evidence\v6-comparison.jpg",[System.Drawing.Imaging.ImageFormat]::Jpeg)
$g.Dispose();$font.Dispose();$bmp.Dispose();$a.Dispose();$b.Dispose()
function artifact($rel){@{path=$rel;sha256=(Get-FileHash (Join-Path $p $rel)).Hash.ToLower()}}
$files=@('v6.py','v6-delivery.ps1','v6-metrics.json','genesis-opening-v6.blend','evidence/opening-v6.png','evidence/v6-comparison.jpg','genesis-opening-v5-refined.blend','evidence/opening-v5-refined.png')
$manifest=@(foreach($f in $files){$x=artifact $f;$x.bytes=(Get-Item (Join-Path $p $f)).Length;$x})
$manifest | ConvertTo-Json -Depth 6 | Set-Content "$p\v6-manifest.json" -Encoding UTF8
$m=Get-Content "$p\v6-metrics.json" -Raw | ConvertFrom-Json
$base=artifact 'genesis-opening-v5-refined.blend'
if($base.sha256 -ne '95787fad13b1e3b27ad62c657d4cf0e1768368bb77ce0049b4ad31a93e12133a'){throw 'V5 hash mismatch'}
$master=artifact 'genesis-opening-v6.blend'
$d=@{
candidate='Genesis II';revision='opening-v6';scope='Panoramic opening, geometry/material study only';status='rejected'
changes='New authored scored loaf; added croissant relief and lower gloss; rebuilt palmier coils; explicit flour agglomerates; three background pilasters.'
referenceStatus='Original concept hash c96b01f78face037741efa5b6db45b1704e74470d85c6bed6e4d6bc8326e8b85 recorded from V5; exact image not accessible in this session, no direct concept comparison or similarity claim.'
comparisonMethod='V5 refined vs V6, same 2400x450 camera and lighting, Cycles 12 samples, 2 CPU threads; visually inspect rendered output, geometric checks as defined.'
artisticReview='Reject promotion: flour is more granular, but hero loses scan detail and scoring is poorly defined; palmier still appears as two separate hollow rolls, not a convincing puff pastry. Croissant retains strong glossy highlights; background pillars are basic. No global visual improvement claimed.'
limitations='Authored geometry not actual product scan; no full scene intersection, occlusion, motion, web, or concept similarity audit. No full HD height. Render timings are independent runs, not causal performance evidence.'
nextObjective='Retain V5 as baseline and selectively port flour; use a source-matched scored sourdough scan or photo-guided sculpt; rebuild one connected heart-shaped laminated palmier, validate isolated closeups before another panorama.'
editableMaster=@{location="$p\genesis-opening-v6.blend";bytes=(Get-Item "$p\genesis-opening-v6.blend").Length;sha256=$master.sha256;availability='Local SOPORTE-IT only; binary not backed up to Git'}
evidence=@{previous=(artifact 'evidence/opening-v5-refined.png');current=(artifact 'evidence/opening-v6.png');comparison=(artifact 'evidence/v6-comparison.jpg');metrics=(artifact 'v6-metrics.json');sourceManifest=(artifact 'v6-manifest.json')}
measurements=@(
@{name='Minimum foreground projected vertex coverage';unit='fraction';method='Same exact camera projection over four foreground base meshes (palmier replacement); not visibility';before=1;after=$m.min_foreground_coverage;direction='higher';tolerance=0},
@{name='Cloth-food triangle overlap pairs';unit='pairs';method='Evaluated BVH triangle intersections; 11 V5 components vs 12 V6 components';before=0;after=0;direction='lower';tolerance=0},
@{name='Explicit flour surface agglomerates';unit='closed mesh components';method='V5 mound alone, V6 ray-sampled surface agglomerates counted during generation; complexity only';before=0;after=$m.flour_agglomerates;direction='higher';tolerance=0},
@{name='Render elapsed time';unit='seconds';method='Independent Cycles panoramic 12-sample two-thread runs; no causal speed claim';before=64.68;after=$m.render_seconds;direction='lower';tolerance=3}
)}
$d|ConvertTo-Json -Depth 12|Set-Content "$p\delivery-v6.json" -Encoding UTF8
@'
# Opening V6 - rejected artistic study

Real Blender/Cycles panoramic render, no concept-art substitution. V5 master hash verified unchanged. See delivery-v6.json for measured results, evidence, limitations and editable master. Flour improves; new hero loses scan detail, score is visually weak, and palmier remains two separate hollow forms. Do not promote, publish or start web integration. Keep V5 as baseline. Next: isolate and source-match hero and palmier before recomposing. Exact reference could not be retrieved in this session.
'@|Set-Content "$p\V6-REVIEW.md" -Encoding UTF8
$copy=@('v6.py','v6-delivery.ps1','v6-metrics.json','v6-manifest.json','delivery-v6.json','V6-REVIEW.md','evidence/opening-v6.png','evidence/v6-comparison.jpg')
foreach($f in $copy){Copy-Item (Join-Path $p $f) (Join-Path $dst $f)}
Set-Location $r
node harness/v1.6/scripts/delivery-gate.mjs progress "$dst\delivery-v6.json"
if($LASTEXITCODE -ne 0){throw 'progress gate failed'}
git add -- ($copy|ForEach-Object{"lab/phase-iii/22-Genesis-Production/$_"})
git diff --cached --stat
git commit -m "Genesis II: record V6 geometry study and reject artistic promotion"
if($LASTEXITCODE -ne 0){throw 'commit failed'}
git push
if($LASTEXITCODE -ne 0){throw 'push failed'}
git log -1 --oneline
