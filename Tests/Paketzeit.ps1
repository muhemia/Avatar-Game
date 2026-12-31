# Frame times of the packaged test version in 1080p, strictly one after the other: a hunt on every map and the pulse of the sense. Nothing else may use the graphics card.
param([string]$Nur='.')
$runs=@(@('Wald','Jagd','JAGD RESULT flags=511','Leuchtwald','-Wald -Held=0'),@('Savanne','Jagd','JAGD RESULT flags=511','Wueste','-Wald -Held=1'),@('Berge','Jagd','JAGD RESULT flags=511','Violettgrat','-Wald -Held=2'),
 @('SpuerWald','Spuersinn','SPUER RESULT','Leuchtwald','-Held=0'),@('SpuerSavanne','Spuersinn','SPUER RESULT','Wueste','-Held=1'),@('SpuerBerge','Spuersinn','SPUER RESULT','Violettgrat','-Held=2'))
foreach($r in $runs | Where-Object {$_[0] -match $Nur}){"== $($r[0])"; try{& "$PSScriptRoot/Lauf.ps1" $r[1] $r[2] -Show 'MESSUNG|RUCKLER' -Width 1920 -Height 1080 -Map "/Game/Maps/$($r[3])" -Extra "$($r[4]) -Messen" -Tag "Zeit-$($r[0])" -Paket | Select-Object -Last 4}catch{"FAIL $($r[0]) $_"}}
