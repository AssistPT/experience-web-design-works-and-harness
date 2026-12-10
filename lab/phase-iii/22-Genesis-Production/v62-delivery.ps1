$ErrorActionPreference='Stop'
$p=$PSScriptRoot;$r='C:\Users\SOPORTE IT\Documents\Creative-Harness-PhaseIII';$dst=Join-Path $r 'lab\phase-iii\22-Genesis-Production'
Add-Type -AssemblyName System.Drawing
function pair($left,$right,$out,$labelA,$labelB,$cropX=-1){
 $a=[Drawing.Bitmap]::FromFile((Join-Path $p $left));$b=[Drawing.Bitmap]::FromFile((Join-Path $p $right))
 if($cropX -ge 0){$crop=$a.Clone((New-Object Drawing.Rectangle ($cropX,0,$b.Width,$b.Height)),$a.PixelFormat);$a.Dispose();$a=$crop}
 if($a.Width -ne $b.Width -or $a.Height -ne $b.Height){throw 'image size mismatch'}
 $w=$a.Width;$h=$a.Height;$bm=New-Object Drawing.Bitmap $w,($h*2+76);$g=[Drawing.Graphics]::FromImage($bm);$g.Clear([Drawing.Color]::FromArgb(24,24,24));$font=New-Object Drawing.Font('Arial',20)
 $g.DrawString($labelA,$font,[Drawing.Brushes]::White,10,4);$g.DrawImage($a,0,38,$w,$h);$g.DrawString($labelB,$font,[Drawing.Brushes]::White,10,($h+42));$g.DrawImage($b,0,($h+76),$w,$h)
 $bm.Save((Join-Path $p $out),[Drawing.Imaging.ImageFormat]::Jpeg);$g.Dispose();$font.Dispose();$bm.Dispose();$a.Dispose();$b.Dispose()
}
pair 'evidence/opening-v5-refined.png' 'evidence/v62-flour-full.png' 'evidence/v62-flour-full-comparison.jpg' 'V5 refined - baseline' 'V5 + flour only - same camera and render settings'
pair 'evidence/v62-flour-full.png' 'evidence/v62-pastry-crop.png' 'evidence/v62-pastry-comparison.jpg' 'V5 original palmier - cropped from full render' 'V6.2 alternative scanned pastry - not a palmier' 744
Add-Type -ReferencedAssemblies 'System.Drawing' -TypeDefinition @'
using System;
using System.Drawing;
public static class V62Diff {
public static double[] Compare(string pa,string pb,int thresholdX){
using(var a=new Bitmap(pa))using(var b=new Bitmap(pb)){
if(a.Size!=b.Size)throw new Exception("Size mismatch");
double[] sum=new double[2],count=new double[2],high=new double[2];
for(int y=0;y<a.Height;y++)for(int x=0;x<a.Width;x++){
var i=a.GetPixel(x,y);var j=b.GetPixel(x,y);int region=x<thresholdX?0:1;
int dr=Math.Abs(i.R-j.R),dg=Math.Abs(i.G-j.G),db=Math.Abs(i.B-j.B);
sum[region]+=dr+dg+db;count[region]++;if(Math.Max(dr,Math.Max(dg,db))>10)high[region]++;
}
return new[]{sum[0]/(count[0]*3),sum[1]/(count[1]*3),high[0]/count[0],high[1]/count[1]};
}}
}
'@
$diff=[V62Diff]::Compare("$p\evidence\opening-v5-refined.png","$p\evidence\v62-flour-full.png",1896)
$stats=@{left_mean_abs_rgb_8bit=$diff[0];right_mean_abs_rgb_8bit=$diff[1];left_fraction_max_channel_delta_gt_10=$diff[2];right_fraction_max_channel_delta_gt_10=$diff[3];method='Pixel-space RGB differences between V5 and full flour-only render; rightmost 504 pixels are expected region including flour; other region can contain indirect light or Monte Carlo changes. Not a perceptual or regression classifier.'}
$stats|ConvertTo-Json|Set-Content "$p\v62-image-diff.json" -Encoding UTF8
function artifact($rel){@{path=$rel;sha256=(Get-FileHash (Join-Path $p $rel)).Hash.ToLower()}}
$files=@('v62-study.py','v62-delivery.ps1','v62-metrics.json','v62-image-diff.json','genesis-opening-v5-refined.blend','genesis-opening-v5-flour-only.blend','genesis-v62-alt-pastry.blend','source/3DPastry003-v62.zip','evidence/v62-flour-full.png','evidence/v62-flour-full-comparison.jpg','evidence/v62-pastry-crop.png','evidence/v62-pastry-comparison.jpg')
$manifest=@(foreach($f in $files){$x=artifact $f;$x.bytes=(Get-Item (Join-Path $p $f)).Length;$x});$manifest|ConvertTo-Json -Depth 6|Set-Content "$p\v62-manifest.json" -Encoding UTF8
$m=Get-Content "$p\v62-metrics.json" -Raw|ConvertFrom-Json
Write-Output ($stats|ConvertTo-Json -Compress)
Write-Output ($m|ConvertTo-Json -Depth 8 -Compress)

