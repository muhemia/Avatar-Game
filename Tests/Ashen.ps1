param([int]$Width=1280,[int]$Height=720)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/..").Path
$engine="$env:USERPROFILE/Epic Games/UE_5.9"
if(!(Test-Path "$engine/Engine")){$engine="$env:ProgramFiles/Epic Games/UE_5.9"}
$log="$root/Saved/Logs/AshenStudy.log"
$p=Start-Process "$engine/Engine/Binaries/Win64/UnrealEditor.exe" -WindowStyle Hidden -WorkingDirectory $root -ArgumentList "`"$root/Mondhain_V1.uproject`" /Game/Maps/Traverse -game -NoSound -nosplash -unattended -NoLiveCoding -MoonTest -AshenStudy -UseFixedTimeStep -fps=60 -RenderOffscreen -windowed -ResX=$Width -ResY=$Height -abslog=`"$log`"" -PassThru
if(!$p.WaitForExit(360000)){throw 'Zeitlimit'}
Select-String 'ASHEN POSE|ASHEN STUDY|: Error:' $log | ForEach-Object {$_.Line}
if(Select-String 'missing usage flag MorphTargets|: Error:|Fatal error|Ensure condition failed' $log -Quiet){throw 'Darstellungsfehler in der Nahaufnahme'}
foreach($required in @('ASHEN DETAIL frame=137 lod=1 bones=77 visible=1','ASHEN DETAIL frame=163 lod=2 bones=77 visible=1','ASHEN FACE 74 blink=1','ASHEN FACE 260 blink=0.000 focus=0.840')){
    if(!(Select-String -SimpleMatch $required $log -Quiet)){throw "Fehlende Aufnahmeprüfung $required"}
}
if($p.ExitCode -or !(Select-String 'ASHEN STUDY flags=15 bones=77 shots=1' $log -Quiet)){throw 'Ashen-Prüfung fehlgeschlagen'}
