$ErrorActionPreference='Stop'
$p=$PSScriptRoot
$qa="$p\tools\Test-Capture.ps1"
Add-Type -AssemblyName System.Drawing
$fixture="$p\tests\synthetic-structural"
foreach($ring in 'ring-low','ring-mid','ring-high','reference'){New-Item -ItemType Directory -Force "$fixture\$ring"|Out-Null}
foreach($name in "ring-high\duplicate.jpg","ring-mid\corrupt.jpg"){ $path=Join-Path $fixture $name; if(Test-Path -LiteralPath $path){Remove-Item -LiteralPath $path} }
for($i=0;$i-lt 54;$i++){
 $ring=@('ring-low','ring-mid','ring-high')[[math]::Floor($i/18)]
 $bmp=New-Object Drawing.Bitmap 1200,1200;$g=[Drawing.Graphics]::FromImage($bmp);$g.Clear([Drawing.Color]::FromArgb(90,110,130));$font=New-Object Drawing.Font('Arial',80)
 $g.DrawString("SYNTHETIC $i",$font,[Drawing.Brushes]::White,40,40);$g.FillEllipse([Drawing.Brushes]::Orange,(50+$i*5),350,600,600)
 $bmp.Save("$fixture\$ring\$i.jpg",[Drawing.Imaging.ImageFormat]::Jpeg);$font.Dispose();$g.Dispose();$bmp.Dispose()
}
Copy-Item "$fixture\ring-low\0.jpg" "$fixture\reference\fixture.jpg"
function RunGate($root,$name){
 $report="$p\reports\$name.json";& powershell.exe -NoProfile -File $qa -CaptureRoot $root -ReportPath $report|Out-Host;$exit=$LASTEXITCODE
 $j=Get-Content $report -Raw|ConvertFrom-Json
 return @{name=$name;exit=$exit;status=$j.status;eligible=$j.eligible;issues=$j.hardIssues}
}
$tests=@()
$tests+=RunGate $fixture 'synthetic-pass'
Copy-Item "$fixture\ring-low\0.jpg" "$fixture\ring-high\duplicate.jpg"
Set-Content "$fixture\ring-mid\corrupt.jpg" 'not an image'
$tests+=RunGate $fixture 'synthetic-negative'
$tests+=RunGate "$p\tests\existing-references" 'existing-references'
$tests+=RunGate "$p\capture\PT-PALMIER-001" 'empty-capture'
if($tests[0].exit-ne 0 -or $tests[0].eligible-ne 54 -or $tests[1].exit-ne 2 -or $tests[2].exit-ne 2 -or $tests[3].exit-ne 2){throw 'Unexpected gate results'}
$negative=Get-Content "$p\reports\synthetic-negative.json" -Raw|ConvertFrom-Json
if(!($negative.images.hardIssues -match 'Duplicate of') -or !($negative.images.hardIssues -match 'Image cannot be decoded')){throw 'Missing negative diagnostics'}
@{tests=$tests;fixtureType='Synthetic images test structure only; never valid photogrammetry evidence';allExpectedResults=$true}|ConvertTo-Json -Depth 7|Set-Content "$p\reports\qa-tests.json" -Encoding UTF8
Write-Output 'ALL_QA_TESTS_PASSED'
