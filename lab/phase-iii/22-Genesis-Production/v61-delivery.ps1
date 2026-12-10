$ErrorActionPreference='Stop'
$p=$PSScriptRoot;$r='C:\Users\SOPORTE IT\Documents\Creative-Harness-PhaseIII';$dst=Join-Path $r 'lab\phase-iii\22-Genesis-Production'
Add-Type -AssemblyName System.Drawing
$im=[Drawing.Bitmap]::FromFile("$p\evidence\v61-palmier-comparison.png")
foreach($i in 0,1){$crop=$im.Clone((New-Object Drawing.Rectangle (($i*720),0,720,780)),$im.PixelFormat);$crop.Save("$p\evidence\v61-palmier-$i.png",[Drawing.Imaging.ImageFormat]::Png);$crop.Dispose()};$im.Dispose()
$base=[Drawing.Bitmap]::FromFile("$p\evidence\opening-v5-refined.png");$new=[Drawing.Bitmap]::FromFile("$p\evidence\v61-flour-crop.png");$w=$new.Width;$h=$new.Height
$crop=$base.Clone((New-Object Drawing.Rectangle (1896,104,$w,$h)),$base.PixelFormat);$bm=New-Object Drawing.Bitmap ($w*2),($h+35);$g=[Drawing.Graphics]::FromImage($bm);$g.Clear([Drawing.Color]::FromArgb(24,24,24));$font=New-Object Drawing.Font('Arial',13);$g.DrawString('V5 baseline',$font,[Drawing.Brushes]::White,4,5);$g.DrawString('V5 + V6 flour only',$font,[Drawing.Brushes]::White,$w+4,5);$g.DrawImage($crop,0,35,$w,$h);$g.DrawImage($new,$w,35,$w,$h);$bm.Save("$p\evidence\v61-flour-comparison.jpg",[Drawing.Imaging.ImageFormat]::Jpeg);$g.Dispose();$bm.Dispose();$crop.Dispose();$base.Dispose();$new.Dispose();$font.Dispose()
function artifact($rel){@{path=$rel;sha256=(Get-FileHash (Join-Path $p $rel)).Hash.ToLower()}}
$files=@('v61-study.py','v61-flour.py','v61-sources.ps1','v61-delivery.ps1','v61-metrics.json','genesis-v61-asset-studio.blend','genesis-opening-v5-flour-only.blend','genesis-opening-v5-refined.blend','source/3DBread003-v61.zip','evidence/v61-source-contact.jpg','evidence/v61-bread-comparison.png','evidence/v61-palmier-comparison.png','evidence/v61-palmier-0.png','evidence/v61-palmier-1.png','evidence/v61-flour-crop.png','evidence/v61-flour-comparison.jpg')
$manifest=@(foreach($f in $files){$x=artifact $f;$x.bytes=(Get-Item (Join-Path $p $f)).Length;$x});$manifest|ConvertTo-Json -Depth 6|Set-Content "$p\v61-manifest.json" -Encoding UTF8
if((artifact 'genesis-opening-v5-refined.blend').sha256 -ne '95787fad13b1e3b27ad62c657d4cf0e1768368bb77ce0049b4ad31a93e12133a'){throw 'Baseline changed'}
$m=Get-Content "$p\v61-metrics.json" -Raw|ConvertFrom-Json
$d=@{
candidate='Genesis II';revision='v6.1-asset-studio';scope='Isolated asset comparison and separate flour-only transfer, not recomposed panorama';status='work-in-progress'
changes='Inspected 16 ambientCG thumbnails, downloaded 3DBread003 HQ 2K CC0 archive and rendered scan against V5. Authored connected palmier strip; copied V6 flour only into separate V5 master.'
referenceStatus='Exact concept original recorded by V5 SHA256 but not retrieved in this session. No direct reference fidelity comparison.'
comparisonMethod='Bread and palmier pair renders under identical studio conditions within each pair, equal maximum horizontal dimensions, left V5 right V6.1. Flour comparison uses crop of locked V5 render vs cropped camera render, near-identical pixel coordinates subject to rounding and render sampling.'
artisticReview='Bread source scan is more flour-coated and lower profile than baseline, not approved as replacement. Palmier connects both spirals but large gaps, seams and pale raw-dough appearance remain; rejected for integration. Flour transfer is visually improved versus smooth mound, still coarse rather than fine powder; separate candidate only.'
limitations='No scan of actual Pan Trillizos product; no self-intersection audit, exact concept match, full scene comparison, motion, or web test. Connectivity is structural only. Studio master has bread visibility as saved; script toggles palmier visibility.'
nextObjective='Obtain photogrammetry of real palmier or use a solid silhouette with shallow compressed layer grooves and toasted texture rather than hollow spiral tubes. Test under controlled lower exposure; recover exact reference and evaluate actual product photographs before reintegration.'
editableMaster=@{location="$p\genesis-v61-asset-studio.blend";bytes=(Get-Item "$p\genesis-v61-asset-studio.blend").Length;sha256=(artifact 'genesis-v61-asset-studio.blend').sha256;availability='Local SOPORTE-IT, not backed up to Git; second flour-only master in manifest'}
evidence=@{previous=(artifact 'evidence/v61-palmier-0.png');current=(artifact 'evidence/v61-palmier-1.png');comparison=(artifact 'evidence/v61-palmier-comparison.png');metrics=(artifact 'v61-metrics.json');sourceManifest=(artifact 'v61-manifest.json')}
measurements=@(
@{name='Palmier connected components';unit='components';method='BMesh edge-connected vertex traversal, normalized base meshes';before=$m.palmier_v5.connected_components;after=$m.palmier_v61.connected_components;direction='lower';tolerance=0},
@{name='Palmier nonmanifold edges';unit='edges';method='BMesh edge manifold predicate';before=$m.palmier_v5.nonmanifold_edges;after=$m.palmier_v61.nonmanifold_edges;direction='lower';tolerance=0},
@{name='Bread nonmanifold edges';unit='edges';method='BMesh edge manifold predicate';before=$m.bread_v5.nonmanifold_edges;after=$m.bread_v61.nonmanifold_edges;direction='lower';tolerance=0}
)}
$d|ConvertTo-Json -Depth 12|Set-Content "$p\delivery-v61.json" -Encoding UTF8
$copy=@('v61-study.py','v61-flour.py','v61-sources.ps1','v61-delivery.ps1','v61-metrics.json','v61-manifest.json','delivery-v61.json','evidence/v61-source-contact.jpg','evidence/v61-bread-comparison.png','evidence/v61-palmier-comparison.png','evidence/v61-palmier-0.png','evidence/v61-palmier-1.png','evidence/v61-flour-crop.png','evidence/v61-flour-comparison.jpg')
foreach($f in $copy){Copy-Item (Join-Path $p $f) (Join-Path $dst $f)}
Set-Location $r;node harness/v1.6/scripts/delivery-gate.mjs progress "$dst\delivery-v61.json";if($LASTEXITCODE -ne 0){throw 'gate failed'}
git add -- ($copy|ForEach-Object{"lab/phase-iii/22-Genesis-Production/$_"})
git commit -m "Genesis II: isolate V6.1 asset studies and preserve flour-only candidate";if($LASTEXITCODE -ne 0){throw 'commit failed'}
git push;if($LASTEXITCODE -ne 0){throw 'push failed'}
git log -1 --oneline
