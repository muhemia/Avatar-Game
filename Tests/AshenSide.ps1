$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/..").Path
$engine="$env:USERPROFILE/Epic Games/UE_5.9"
if(!(Test-Path "$engine/Engine")){$engine="$env:ProgramFiles/Epic Games/UE_5.9"}
$log="$root/Saved/Logs/AshenSide.log"
$p=Start-Process "$engine/Engine/Binaries/Win64/UnrealEditor.exe" -WindowStyle Hidden -WorkingDirectory $root -ArgumentList "`"$root/Mondhain_V1.uproject`" /Game/Maps/Traverse -game -NoSound -nosplash -unattended -NoLiveCoding -MoonTest -TraverseTest -AshenSide -UseFixedTimeStep -fps=60 -RenderOffscreen -windowed -ResX=1280 -ResY=720 -abslog=`"$log`"" -PassThru
if(!$p.WaitForExit(360000)){throw 'Zeitlimit'}
Select-String 'ASHEN |: Error:' $log | ForEach-Object {$_.Line}
if($p.ExitCode -or !(Select-String 'ASHEN SIDE flags=1023' $log -Quiet)){throw 'Seitenlauf fehlgeschlagen'}
