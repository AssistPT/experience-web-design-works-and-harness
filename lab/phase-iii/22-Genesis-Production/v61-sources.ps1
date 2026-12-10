$ErrorActionPreference='Stop'
$p=$PSScriptRoot; $out=Join-Path $p 'source\v61-thumbnails'; New-Item -ItemType Directory -Force $out|Out-Null
Add-Type -AssemblyName System.Drawing
$ids=@(1..13|ForEach-Object{'3DBread{0:000}' -f $_})+@(1..3|ForEach-Object{'3DPastry{0:000}' -f $_})
$bmp=New-Object Drawing.Bitmap 1024,1120;$g=[Drawing.Graphics]::FromImage($bmp);$g.Clear([Drawing.Color]::FromArgb(35,35,35));$f=New-Object Drawing.Font('Arial',14)
for($i=0;$i -lt $ids.Count;$i++){ $id=$ids[$i];$file=Join-Path $out "$id.jpg";try{if(!(Test-Path $file)){Invoke-WebRequest -UseBasicParsing "https://acg-media.struffelproductions.com/file/ambientCG-Web/media/thumbnail/256-JPG-242424/$id.jpg" -OutFile $file -TimeoutSec 12};$im=[Drawing.Image]::FromFile($file);$x=($i%4)*256;$y=[math]::Floor($i/4)*280;$g.DrawImage($im,$x,$y,256,256);$im.Dispose();$g.DrawString($id,$f,[Drawing.Brushes]::White,$x+5,$y+256)}catch{Write-Output "$id failed"}}
$bmp.Save("$p\evidence\v61-source-contact.jpg",[Drawing.Imaging.ImageFormat]::Jpeg);$g.Dispose();$bmp.Dispose();$f.Dispose()
