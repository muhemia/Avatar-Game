# One replay on Traverse with screenshots. Example: Tests\Lauf.ps1 AshenForm 'ASHEN FORM DONE'
param([Parameter(Mandatory=$true)][string]$Case,[string]$Expect,[string]$Show='RESULT|DONE',[int]$Width=960,[int]$Height=540,[int]$Hz=60,[switch]$NoRender,[string]$Extra='',[string]$Tag='Lauf',[string]$Map='/Game/Maps/Traverse',[int]$Sekunden=300,[switch]$Ton,[switch]$Paket,[switch]$Fenster)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/..").Path
$ue="$env:USERPROFILE/Epic Games/UE_5.9/Engine"
if(!(Test-Path "$ue/Binaries/Win64/UnrealEditor.exe")){$ue="$env:ProgramFiles/Epic Games/UE_5.9/Engine"}
$log="$root/Saved/Logs/$Tag-$Case-$Hz.log"
$screen=if($NoRender){'-NullRHI'}elseif($Fenster){"-windowed -ResX=$Width -ResY=$Height"}else{"-RenderOffscreen -windowed -ResX=$Width -ResY=$Height"}
# -Paket runs the packaged test version from Tools\Paket.ps1 -Probe instead of the editor.
$exe=if($Paket){"$root/Windows/Probe/Mondhain_V1/Binaries/Win64/Mondhain_V1.exe"}else{"$ue/Binaries/Win64/UnrealEditor.exe"}
$start=if($Paket){"$Map"}else{"`"$root/Mondhain_V1.uproject`" $Map -game"}
$p=Start-Process $exe -WindowStyle $(if($Fenster){"Normal"}else{"Hidden"}) -WorkingDirectory $root -PassThru -ArgumentList "$start $(if(!$Ton){'-NoSound'}) -nosplash -unattended -NoLiveCoding -NoSteam -ModelContextProtocolPort=$(Get-Random -Minimum 20000 -Maximum 40000) -MoonTest -$Case $Extra $(if($Paket){"-Blickdatei=`"`"$root/Tests/Waldblicke.txt`"`""}) -UseFixedTimeStep -fps=$Hz $screen -abslog=`"$log`""
if(!$p.WaitForExit($Sekunden*1000)){$p.Kill();throw 'Zeitlimit'}
Select-String -CaseSensitive "$Show|: Error:|Ensure condition failed|Fatal error" $log | ForEach-Object {$_.Line -replace '^\[[^\]]*\]\[[^\]]*\]LogTemp: Display: ',''}
if(Select-String ': Error:|Fatal error|Ensure condition failed' $log -Quiet){throw "Unreal-Fehler in $log"}
if($p.ExitCode -or ($Expect -and !(Select-String $Expect $log -Quiet))){throw "$Case nicht bestanden"}
Write-Output "PASS $Case $Hz"
