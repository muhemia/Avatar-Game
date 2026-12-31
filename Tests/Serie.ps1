param([string]$Prefix='P1',[int]$Parallelism=3)
$ErrorActionPreference='Stop'
$cases=@(Get-Content "$PSScriptRoot/Referenz15.txt" | ForEach-Object { $_.Split('|')[0] }) + @('MoonLab-30','MoonLab-60','MoonLab-120')
if($Parallelism -le 1){
 # One Unreal process at a time, also works with Windows PowerShell 5.1.
 foreach($id in $cases){
  $test,$rate=$id.Split('-')
  $render=$test -in 'MoonMenu','MoonBow','MoonHunt','MoonBird','MoonFauna' -or ($test -eq 'MoonLab' -and $rate -eq 60)
  & "$PSScriptRoot/Replay.ps1" $test $rate -Prefix $Prefix -Render:$render | Select-String 'PASS'
 }
}
else{ $cases | ForEach-Object -ThrottleLimit $Parallelism -Parallel {
 $test,$rate=$_.Split('-')
 $render=$test -in 'MoonMenu','MoonBow','MoonHunt','MoonBird','MoonFauna' -or ($test -eq 'MoonLab' -and $rate -eq 60)
 & "$using:PSScriptRoot/Replay.ps1" $test $rate -Prefix $using:Prefix -Render:$render | Select-String 'PASS'
} }
foreach($id in $cases) {
 & "$PSScriptRoot/Check.ps1" "$PSScriptRoot/../Saved/Logs/$Prefix-$id.log" ($id.Split('-')[0])
}
& "$PSScriptRoot/Vergleich.ps1" $Prefix
