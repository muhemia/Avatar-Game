# Runs scripts of this folder as Unreal commandlets, one after the other. Example: Tools\AshenNeu\Unreal.ps1 Import -Held Gelb,Violett
param([Parameter(Mandatory=$true)][string]$Skript,[string[]]$Held=@('Ashen'),[int]$Minuten=9)
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$ue="$env:USERPROFILE/Epic Games/UE_5.9/Engine"
if(!(Test-Path "$ue/Binaries/Win64/UnrealEditor-Cmd.exe")){$ue="$env:ProgramFiles/Epic Games/UE_5.9/Engine"}
foreach($h in $Held){
$env:HELD=$h; $log="$root/Saved/Logs/AshenNeu-$Skript-$h.log"
$p=Start-Process "$ue/Binaries/Win64/UnrealEditor-Cmd.exe" -WindowStyle Hidden -WorkingDirectory $root -PassThru -ArgumentList "`"$root/Mondhain_V1.uproject`" -run=pythonscript -script=`"$PSScriptRoot/$Skript.py`" -unattended -nosplash -NoSound -nop4 -AllowCommandletRendering -HeldImport -abslog=`"$log`""
if(!$p.WaitForExit($Minuten*60000)){$p.Kill();throw 'Zeitlimit'}
Select-String 'PROBE |LogPython: Error|Fatal error|Assertion failed' -CaseSensitive $log | ForEach-Object {$_.Line -replace '^.*?(PROBE |LogPython: )','$1'}
"$h exit $($p.ExitCode)"
}
Remove-Item Env:HELD
