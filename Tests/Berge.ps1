# Route tests of the mountain map without rendering. Example: Tests\Berge.ps1 -Linien Ga,Ta -Raten 60
param([string[]]$Linien=@('Ga','Gb','Gc','Ta','Aa'),[int[]]$Raten=@(60),[int]$Held=2)
$fail=0
foreach($hz in $Raten){foreach($l in $Linien){
 try{& "$PSScriptRoot/Lauf.ps1" WaldLauf "WALD RESULT line=$l .* PASS" -Show 'WRONG$|WALD RESULT' -NoRender -Hz $hz -Map /Game/Maps/Violettgrat -Extra "-Weg=$l -Fein -Held=$Held" -Tag "Berg$l"}catch{$fail++;"FAIL $l $hz $($_.Exception.Message)"}
}}
if($fail){throw "$fail Wege nicht bestanden"}
