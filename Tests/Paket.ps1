# Forest lines and hunts in the packaged test version. It never touches the project, so four runs may share the machine.
param([int]$Hz=60)
$root=(Resolve-Path "$PSScriptRoot/..").Path; $m='/Game/Maps/Leuchtwald'
$runs=@(
 @('WaldM','WaldLauf','WALD RESULT line=M .* PASS','WRONG$|WALD RESULT','-Weg=M'),@('WaldK','WaldLauf','WALD RESULT line=K .* PASS','WRONG$|WALD RESULT','-Weg=K'),
 @('WaldN','WaldLauf','WALD RESULT line=N .* PASS','WRONG$|WALD RESULT','-Weg=N'),@('WaldS','WaldLauf','WALD RESULT line=S .* PASS','WRONG$|WALD RESULT','-Weg=S'),
 @('PVelis','Jagd','JAGD RESULT flags=511','JAGD RESULT','-Wald'),@('PKeiler','JagdTier','TIERJAGD RESULT tier=1 flags=511','TIERJAGD RESULT','-Tier=1'),
 @('PVogel','JagdTier','TIERJAGD RESULT tier=2 flags=511','TIERJAGD RESULT','-Tier=2'),@('PReise','ReiseLauf','REISE RESULT flags=4095','REISE RESULT','-Reise'))
$fail=0; $jobs=@()
foreach($r in $runs){
 while(@($jobs | Where-Object State -eq 'Running').Count -ge 4){Start-Sleep -Milliseconds 400}
 $jobs+=Start-Job -Name $r[0] -ArgumentList $root,$r,$Hz,$m -ScriptBlock {param($root,$r,$hz,$m) & "$root/Tests/Lauf.ps1" $r[1] $r[2] -Show $r[3] -NoRender -Hz $hz -Map $m -Extra $r[4] -Tag $r[0] -Paket}
}
foreach($j in $jobs){$j | Wait-Job | Out-Null; $o=Receive-Job $j -ErrorAction SilentlyContinue -ErrorVariable e; $o; if($j.State -eq 'Failed' -or $e){$fail++; "FAIL $($j.Name) $($j.ChildJobs[0].JobStateInfo.Reason.Message)"}; Remove-Job $j}
if($fail){"$fail nicht bestanden"; exit 1}; "ALLE BESTANDEN $Hz"
