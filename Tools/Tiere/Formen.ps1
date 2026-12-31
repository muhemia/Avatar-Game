# Builds several animals in Blender side by side and puts the pictures on one sheet. Example: Tools\Tiere\Formen.ps1 Laufvogel Flamme,Hengst -Schnell
param([Parameter(Mandatory=$true)][string]$Skript,[Parameter(Mandatory=$true)][string[]]$Formen,[string]$Blick='Seite',[switch]$Schnell)
$root=(Resolve-Path "$PSScriptRoot/../..").Path; $out="$root\Saved\Modell"; New-Item -ItemType Directory -Force $out | Out-Null
$blender='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$jobs=foreach($f in $Formen){ Start-Process $blender -WindowStyle Hidden -PassThru -WorkingDirectory $root -RedirectStandardOutput "$out\$Skript-$f.log" -RedirectStandardError "$out\$Skript-$f.err" -ArgumentList "-b --factory-startup -P Tools/Tiere/$Skript.py -- form=$f `"bilder=$out`" $(if($Schnell){'schnell'})" }
$jobs | Wait-Process
foreach($f in $Formen){ Select-String -Path "$out\$Skript-$f.log","$out\$Skript-$f.err" -Pattern 'INFO|Error:|Traceback|line \d' | Select-Object -Last 6 | ForEach-Object Line }
Add-Type -AssemblyName System.Drawing
$cols=[Math]::Min(2,$Formen.Count); $rows=[Math]::Ceiling($Formen.Count/$cols); $bmp=New-Object Drawing.Bitmap ($cols*1000),($rows*800); $g=[Drawing.Graphics]::FromImage($bmp); $i=0
foreach($f in $Formen){ $p="$out\${Skript}_${f}_$Blick.png"; if(Test-Path $p){ $im=[Drawing.Image]::FromFile($p); $g.DrawImage($im,($i%$cols)*1000,[Math]::Floor($i/$cols)*800,1000,800); $im.Dispose() }; $i++ }
$g.Dispose(); $bmp.Save("$out\Blatt_${Skript}_$Blick.png"); $bmp.Dispose()
