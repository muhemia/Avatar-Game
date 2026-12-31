# Runs one of the sound scripts as an Unreal commandlet. Example: Tools\Klang\Unreal.ps1
param([string]$Skript="Import",[string]$Extra='',[int]$Minuten=9)
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$ue="$env:USERPROFILE/Epic Games/UE_5.9/Engine"
if(!(Test-Path "$ue/Binaries/Win64/UnrealEditor-Cmd.exe")){$ue="$env:ProgramFiles/Epic Games/UE_5.9/Engine"}
$log="$root/Saved/Logs/Klang-$Skript.log"
$p=Start-Process "$ue/Binaries/Win64/UnrealEditor-Cmd.exe" -WindowStyle Hidden -WorkingDirectory $root -PassThru -ArgumentList "`"$root/Mondhain_V1.uproject`" -run=pythonscript -script=`"$PSScriptRoot/$Skript.py`" -unattended -nosplash -NoSound -nop4 -AllowCommandletRendering -KlangImport $Extra -abslog=`"$log`""
if(!$p.WaitForExit($Minuten*60000)){$p.Kill();throw 'Zeitlimit'}
Select-String 'PROBE |LogPython: Error|Fatal error|Assertion failed' -CaseSensitive $log | ForEach-Object {$_.Line -replace '^.*?(PROBE |LogPython: )','$1'}
"exit $($p.ExitCode)"
