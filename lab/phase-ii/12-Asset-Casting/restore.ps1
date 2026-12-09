param([Parameter(Mandatory=$true)][string]$Blender)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
New-Item -ItemType Directory source,evidence -Force|Out-Null
$expected=(Get-Content metrics.json -Raw|ConvertFrom-Json).source_zip_sha256
if(!(Test-Path source/bread.zip)){
  Invoke-WebRequest -UseBasicParsing 'https://ambientcg.com/get?file=3DBread007_HQ-2K-JPG.zip' -OutFile source/bread.zip
}
if((Get-FileHash source/bread.zip -Algorithm SHA256).Hash.ToLower() -ne $expected){throw 'Source package differs from the recorded asset. Do not silently replace it.'}
Expand-Archive source/bread.zip source/bread -Force
& $Blender -b -t 2 --python-exit-code 1 --python casting.py
if($LASTEXITCODE){throw 'Casting failed'}
