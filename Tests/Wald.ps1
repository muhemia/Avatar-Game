# Route tests of the forest without rendering. Example: Tests\Wald.ps1 -Linien M,K -Raten 60
param([string[]]$Linien=@('M','K','N','S'),[int[]]$Raten=@(60))
$fail=0
foreach($hz in $Raten){foreach($l in $Linien){
 try{& "$PSScriptRoot/Lauf.ps1" WaldLauf "WALD RESULT line=$l .* PASS" -Show 'WRONG$|WALD RESULT' -NoRender -Hz $hz -Map /Game/Maps/Leuchtwald -Extra "-Weg=$l" -Tag "Wald$l"}catch{$fail++;"FAIL $l $hz $($_.Exception.Message)"}
}}
if($fail){throw "$fail Wege nicht bestanden"}
