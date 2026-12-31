# Every biome with its own hunter in the packaged test version: journey, hunts, routes, change of map. -Zugleich runs share the machine, about 2 GB each.
# Example: Tests\Gesamt.ps1 -Hz 60 -Nur 'Reise|Wechsel'
param([int]$Hz=60,[string]$Nur='.',[int]$Zugleich=4)
$root=(Resolve-Path "$PSScriptRoot/..").Path; $w='/Game/Maps/Leuchtwald'; $d='/Game/Maps/Wueste'; $b='/Game/Maps/Violettgrat'
$runs=@()
foreach($h in @(@('Rot',0,$w),@('Gelb',1,$d),@('Violett',2,$b))){
 $n=$h[0]; $x="-Held=$($h[1])"
 $runs+=,@("$n-Reise",'ReiseLauf','REISE RESULT flags=4095','REISE RESULT',"-Reise $x",$h[2])
 $runs+=,@("$n-Jagd1",'Jagd','JAGD RESULT flags=511','JAGD RESULT',"-Wald $x",$h[2])
 $runs+=,@("$n-Jagd2",'JagdTier','TIERJAGD RESULT tier=1 flags=511','TIERJAGD RESULT',"-Tier=1 $x",$h[2])
 # The bird may die before it leaves feathers, that is 495 or 491 and still a finished hunt.
 $runs+=,@("$n-Jagd3",'JagdTier','TIERJAGD RESULT tier=2 flags=(511|495|491)','TIERJAGD RESULT',"-Tier=2 $x",$h[2])
}
foreach($l in 'M','K','N','S','A'){$runs+=,@("Wald-$l",'WaldLauf',"WALD RESULT line=$l .* PASS",'WRONG$|WALD RESULT',"-Weg=$l",$w)}
foreach($l in 'M','K','N','S'){$runs+=,@("Wueste-$l",'WaldLauf',"WALD RESULT line=$l .* PASS",'WRONG$|WALD RESULT',"-Weg=$l",$d)}
foreach($l in 'Ga','Gb','Gc','Ta','Aa'){$runs+=,@("Berg-$l",'WaldLauf',"WALD RESULT line=$l .* PASS",'WRONG$|WALD RESULT',"-Weg=$l -Fein",$b)}
$runs+=,@('Wechsel-Gelb','Wechsel','WECHSEL RESULT flags=7','WECHSEL RESULT','-Reise -Held=1',$w)
$runs+=,@('Wechsel-Violett','Wechsel','WECHSEL RESULT flags=7','WECHSEL RESULT','-Reise -Held=2',$w)
$runs+=,@('Schleichen','Schleichen','SCHLEICH RESULT 12 von 12','SCHLEICH RESULT','',$w)
$runs+=,@('Herde','Herdenjagd','HERDE RESULT 5 von 5','HERDE RESULT','-Held=0',$w)
$runs=@($runs | Where-Object {$_[0] -match $Nur}); $fail=0; $jobs=@()
foreach($r in $runs){
 while(@($jobs | Where-Object State -eq 'Running').Count -ge $Zugleich){Start-Sleep -Milliseconds 400}
 $jobs+=Start-Job -Name $r[0] -ArgumentList $root,$r,$Hz -ScriptBlock {param($root,$r,$hz) & "$root/Tests/Lauf.ps1" $r[1] $r[2] -Show $r[3] -NoRender -Hz $hz -Map $r[5] -Extra $r[4] -Tag "G-$($r[0])" -Sekunden 600 -Paket}
}
foreach($j in $jobs){$j | Wait-Job | Out-Null; $o=Receive-Job $j -ErrorAction SilentlyContinue -ErrorVariable e; "== $($j.Name)"; $o | Select-Object -Last 6; if($j.State -eq 'Failed' -or $e){$fail++; "FAIL $($j.Name) $($j.ChildJobs[0].JobStateInfo.Reason.Message)"}; Remove-Job $j}
if($fail){"$fail von $($runs.Count) nicht bestanden"; exit 1}; "ALLE $($runs.Count) BESTANDEN $Hz"