# Everything that touches the mountains and the violet Ashen, in the editor build without a picture, one run after the other.
# Needs no lock, but 6 GB of free memory. Writes Saved\Bergserie.txt. Example: Tests\Bergserie.ps1 -Raten 60,30 -Nur 'Weg|Gemse'
param([int[]]$Raten=@(60),[string]$Nur='.')
$root=(Resolve-Path "$PSScriptRoot/..").Path; $b='/Game/Maps/Violettgrat'; $w='/Game/Maps/Leuchtwald'; $out="$root\Saved\Bergserie.txt"; $fail=0; Remove-Item $out -ErrorAction SilentlyContinue
$runs=@(); foreach($l in 'Ga','Gb','Gc','Ta','Aa'){$runs+=,@("Weg-$l",'WaldLauf',"WALD RESULT line=$l .* PASS",'WALD RESULT',"-Weg=$l -Fein -Held=2",$b)}
$runs+=,@('Gemse','WaldLauf','GEMSE RESULT.*PASS','GEMSE RESULT','-Bergsteigen -Gemse -Held=2',$b)
$runs+=,@('Jagd1','Jagd','JAGD RESULT flags=511','JAGD RESULT','-Wald -Held=2',$b)
$runs+=,@('Jagd2','JagdTier','TIERJAGD RESULT tier=1 flags=511','TIERJAGD RESULT','-Tier=1 -Held=2',$b)
$runs+=,@('Jagd3','JagdTier','TIERJAGD RESULT tier=2 flags=(511|495|491)','TIERJAGD RESULT','-Tier=2 -Held=2',$b)
$runs+=,@('Reise','ReiseLauf','REISE RESULT flags=4095','REISE RESULT','-Reise -Held=2',$b)
$runs+=,@('Wechsel','Wechsel','WECHSEL RESULT flags=7','WECHSEL RESULT','-Reise -Held=2',$w)
$runs+=,@('Spuersinn','Spuersinn','SPUER RESULT 12 von 12','SPUER (FALSCH|RESULT)','-Held=2',$b)
$runs+=,@('Schleichen','Schleichen','SCHLEICH RESULT 12 von 12','SCHLEICH RESULT','',$w)
$runs+=,@('Steigen','WaldLauf','STEIGEN RESULT.*PASS','STEIGEN (RESULT|.*NICHT)','-Bergsteigen -Held=2 -Richtungen=31',$b)
foreach($hz in $Raten){foreach($r in $runs | Where-Object {$_[0] -match $Nur}){
 while((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB -lt 6){Start-Sleep 5}
 $o=& {try{& "$PSScriptRoot/Lauf.ps1" $r[1] $r[2] -Show $r[3] -NoRender -Hz $hz -Map $r[5] -Extra $r[4] -Tag "B-$($r[0])" -Sekunden 900}catch{"FAIL $($r[0]) $hz $_"}} *>&1 | ForEach-Object {"$_"}
 if($o -match '^FAIL'){$fail++}; "== $($r[0]) $hz",$o | Out-File $out -Append -Encoding utf8 -Width 220
}}
$(if($fail){"ENDE $fail nicht bestanden"}else{'ENDE ALLE BESTANDEN'}) | Out-File $out -Append -Encoding utf8
