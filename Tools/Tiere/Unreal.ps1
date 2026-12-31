# Runs one of the animal scripts as an Unreal commandlet. Example: Tools\Tiere\Unreal.ps1 Import
param([Parameter(Mandatory=$true)][string]$Skript,[string]$Extra='',[int]$Minuten=9)
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$ue="$env:USERPROFILE/Epic Games/UE_5.9/Engine"
if(!(Test-Path "$ue/Binaries/Win64/UnrealEditor-Cmd.exe")){$ue="$env:ProgramFiles/Epic Games/UE_5.9/Engine"}
$log="$root/Saved/Logs/Tiere-$Skript.log"
$p=Start-Process "$ue/Binaries/Win64/UnrealEditor-Cmd.exe" -WindowStyle Hidden -WorkingDirectory $root -PassThru -ArgumentList "`"$root/Mondhain_V1.uproject`" -run=pythonscript -script=`"$PSScriptRoot/$Skript.py`" -unattended -nosplash -NoSound -nop4 -AllowCommandletRendering -TiereImport $Extra -abslog=`"$log`""
if(!$p.WaitForExit($Minuten*60000)){$p.Kill();throw 'Zeitlimit'}
Select-String 'PROBE |LogPython: Error|Fatal error|Assertion failed' -CaseSensitive $log | ForEach-Object {$_.Line -replace '^.*?(PROBE |LogPython: )','$1'}
"exit $($p.ExitCode)"
