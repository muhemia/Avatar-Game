# Runs one of the desert scripts as an Unreal commandlet. Example: Tools\Wueste\Unreal.ps1 Karte
param([Parameter(Mandatory=$true)][string]$Skript,[string]$Extra='',[int]$Minuten=9)
$root=(Resolve-Path "$PSScriptRoot/../..").Path
# While ..\.unreal-vorrang exists another thread goes first: no new start, and the rest of a chain gives up the lock.
$vorrang=Join-Path (Split-Path $root -Parent) '.unreal-vorrang'; if((Test-Path $vorrang) -and !(Test-Path "$vorrang\Mondhain_V1_Wueste")){throw 'Vorrang'}
$ue="$env:USERPROFILE/Epic Games/UE_5.9/Engine"
if(!(Test-Path "$ue/Binaries/Win64/UnrealEditor-Cmd.exe")){$ue="$env:ProgramFiles/Epic Games/UE_5.9/Engine"}
$log="$root/Saved/Logs/Wueste-$Skript.log"
$p=Start-Process "$ue/Binaries/Win64/UnrealEditor-Cmd.exe" -WindowStyle Hidden -WorkingDirectory $root -PassThru -ArgumentList "`"$root/Mondhain_V1.uproject`" -run=pythonscript -script=`"$PSScriptRoot/$Skript.py`" -unattended -nosplash -NoSound -nop4 -AllowCommandletRendering -TiereImport $Extra -abslog=`"$log`""
if(!$p.WaitForExit($Minuten*60000)){$p.Kill();throw 'Zeitlimit'}
Select-String 'PROBE |LogPython: Error|Fatal error|Assertion failed' -CaseSensitive $log | ForEach-Object {$_.Line -replace '^.*?(PROBE |LogPython: )','$1'}
"exit $($p.ExitCode)"
if((Test-Path $vorrang) -and !(Test-Path "$vorrang\Mondhain_V1_Wueste")){throw 'Vorrang'}
