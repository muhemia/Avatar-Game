$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/..").Path
$ue="$env:USERPROFILE/Epic Games/UE_5.9/Engine"
if(!(Test-Path "$ue/Binaries/Win64/UnrealEditor.exe")){$ue="$env:ProgramFiles/Epic Games/UE_5.9/Engine"}
$project="$root/Mondhain_V1.uproject"
foreach($test in 'AshenStudy','TraverseTest','AshenRun'){
 $log="$root/Saved/Logs/Keys-$test.log"
 $process=Start-Process "$ue/Binaries/Win64/UnrealEditor.exe" -WindowStyle Hidden -WorkingDirectory $root -ArgumentList "`"$project`" /Game/Maps/Traverse -game -NoSound -nosplash -unattended -NoLiveCoding -MoonTest -$test -AshenRecord -UseFixedTimeStep -fps=60 -nullrhi -abslog=`"$log`"" -PassThru
 if(!$process.WaitForExit(240000)){throw 'timeout'}
 Select-String 'ASHEN RECORD|ASHEN STUDY|RIDGE RESULT|: Error:' $log |ForEach-Object {$_.Line}|Select-Object -First 6
 if($process.ExitCode -or !(Select-String 'ASHEN RECORD frames=\d+ saved=1' $log -Quiet)){throw $test}
}
