param(
 [Parameter(Mandatory=$true)][string]$CaptureRoot,
 [Parameter(Mandatory=$true)][string]$ReportPath
)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System;
using System.Drawing;
public static class CaptureImageQA {
 public static double[] Inspect(string path) {
  using(var raw=new Bitmap(path)) {
   int w=raw.Width,h=raw.Height;
   using(var im=new Bitmap(320,240)) {
    using(var g=Graphics.FromImage(im)) {
     g.InterpolationMode=System.Drawing.Drawing2D.InterpolationMode.HighQualityBilinear;
     g.DrawImage(raw,0,0,320,240);
    }
    double[,] l=new double[320,240]; double dark=0,bright=0;
    for(int y=0;y<240;y++)for(int x=0;x<320;x++){
     var c=im.GetPixel(x,y);double v=.2126*c.R+.7152*c.G+.0722*c.B;l[x,y]=v;
     if(v<=5)dark++;if(v>=250)bright++;
    }
    double sum=0,sq=0,n=0;
    for(int y=1;y<239;y++)for(int x=1;x<319;x++){
     double v=4*l[x,y]-l[x-1,y]-l[x+1,y]-l[x,y-1]-l[x,y+1];
     sum+=v;sq+=v*v;n++;
    }
    return new[]{(double)w,(double)h,sq/n-(sum/n)*(sum/n),dark/76800,bright/76800};
   }
  }
 }
}
'@
$root=(Resolve-Path -LiteralPath $CaptureRoot).Path
$rings=@('ring-low','ring-mid','ring-high')
$seen=@{};$items=New-Object System.Collections.Generic.List[object];$counts=@{};$issues=New-Object System.Collections.Generic.List[string]
foreach($ring in $rings){
 $dir=Join-Path $root $ring;$counts[$ring]=0
 if(!(Test-Path -LiteralPath $dir -PathType Container)){$issues.Add("Missing ring: $ring");continue}
 foreach($f in @(Get-ChildItem -LiteralPath $dir -File|Where-Object Extension -in '.jpg','.jpeg','.png'|Sort-Object Name)){
  $hard=@();$advisory=@();$w=0;$h=0;$focus=$null;$dark=$null;$bright=$null
  $hash=(Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash.ToLower()
  if($seen.ContainsKey($hash)){$hard+="Duplicate of $($seen[$hash])"}else{$seen[$hash]="$ring/$($f.Name)"}
  try{
   $v=[CaptureImageQA]::Inspect($f.FullName);$w=[int]$v[0];$h=[int]$v[1];$focus=[math]::Round($v[2],2);$dark=[math]::Round($v[3],4);$bright=[math]::Round($v[4],4)
   if([math]::Min($w,$h)-lt 1200){$hard+='Short edge below 1200 px'}
   if($focus-lt 45){$advisory+='Low global detail score: inspect focus manually'}
   if($dark-gt .2 -or $bright-gt .2){$advisory+='Large clipped/shadow area: inspect manually'}
  }catch{$hard+='Image cannot be decoded'}
  if(!$hard.Count){$counts[$ring]++}
  $items.Add([pscustomobject]@{path="$ring/$($f.Name)";sha256=$hash;width=$w;height=$h;laplacianVariance=$focus;darkFraction=$dark;brightFraction=$bright;hardIssues=$hard;advisories=$advisory})
 }
 if($counts[$ring]-lt 18){$issues.Add("$ring has $($counts[$ring]) eligible images; minimum 18")}
}
$total=($counts.Values|Measure-Object -Sum).Sum
if($total-lt 54){$issues.Add('Fewer than 54 eligible distinct images')}
$refs=@(Get-ChildItem -LiteralPath (Join-Path $root 'reference') -File -ErrorAction SilentlyContinue|Where-Object Extension -in '.jpg','.jpeg','.png'|Where-Object {try{[void][CaptureImageQA]::Inspect($_.FullName);$true}catch{$false}})
if(!$refs.Count){$issues.Add('Missing scale/reference photo')}
$bad=@($items|Where-Object {$_.hardIssues.Count -gt 0})
if($bad.Count){$issues.Add("$($bad.Count) images have hard issues; remove or recapture")}
$report=[ordered]@{schema='PT-capture-QA-v1';captureId=(Split-Path $root -Leaf);timestampUtc=(Get-Date).ToUniversalTime().ToString('o');structuralPass=($issues.Count-eq 0);status=$(if($issues.Count){'blocked'}else{'ready-for-manual-review'});eligible=$total;perRing=$counts;referenceFiles=$refs.Count;hardIssues=@($issues.ToArray());advisoryImageCount=@($items|Where-Object {$_.advisories.Count-gt 0}).Count;images=@($items.ToArray());limitations='Filename/folder labels do not establish actual camera angles; hashes detect exact duplicates only. Global focus/exposure scores are advisory heuristics. Human must verify same rigid object, overlap, sharpness, scale and complete coverage. No reconstruction was performed.'}
$parent=Split-Path -Parent $ReportPath;if($parent){New-Item -ItemType Directory -Force $parent|Out-Null}
$report|ConvertTo-Json -Depth 8|Set-Content -LiteralPath $ReportPath -Encoding UTF8
[pscustomobject]@{status=$report.status;eligible=$total;perRing=$counts;hardIssues=$report.hardIssues;report=$ReportPath}|ConvertTo-Json -Depth 4
if($issues.Count){exit 2}
exit 0

