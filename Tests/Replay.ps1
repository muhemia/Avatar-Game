param([ValidateSet("SideMap","SideTraining","SideReference","TraverseTest","MoonLab","MoonBird","MoonFork","MoonHigh","MoonChase","MoonHunt","MoonFauna","MoonArrow","MoonTour","MoonClimb","MoonPark","Main","MoonFlow","MoonControl","MoonGround","MoonWall","MoonLanes","MoonArt","MoonMenu","MoonBow","MoonWild","MoonTurn","AshBrake")][string]$Case="Main",[ValidateSet(30,60,120)][int]$Hz=60,[switch]$Render,[switch]$Film,[string]$Prefix="Test")
$ErrorActionPreference="Stop"
if($Case -eq 'MoonMenu'){$Render=$true}
if($Case -notin 'TraverseTest','MoonLab','MoonHigh','MoonChase','MoonArrow','Main','MoonFlow','MoonPark','MoonClimb','MoonTour' -and $Hz -ne 60){throw 'Dieser Ablauf ist auf 60 Hz abgestimmt.'}
$root=(Resolve-Path "$PSScriptRoot/..").Path
$engine="$env:USERPROFILE\Epic Games\UE_5.9"
if(!(Test-Path "$engine\Engine")){$engine="$env:ProgramFiles\Epic Games\UE_5.9"}
if(!(Test-Path "$engine\Engine")){$engine=(Get-ItemProperty 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.9').InstalledDirectory}
$exe="$engine\Engine\Binaries\Win64\UnrealEditor.exe"
$log="$root\Saved\Logs\$Prefix-$Case-$Hz.log"
New-Item -ItemType Directory -Force "$root\Saved\Logs" | Out-Null
$options=@("`"$root\Mondhain_V1.uproject`"",'-game','-unattended','-nosplash','-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False','-NoLiveCoding','-NoSound','-NoSteam','-MoonTest','-UseFixedTimeStep',"-fps=$Hz","-abslog=`"$log`"")
if($Case -eq 'MoonLab'){$options=@($options[0],'/Game/Integration16')+$options[1..($options.Length-1)]}
elseif($Case -notin 'TraverseTest','SideMap'){$options=@($options[0],'/Engine/Maps/Entry','-Reference16')+$options[1..($options.Length-1)]}
else{$options=@($options[0],'/Game/Maps/Traverse')+$options[1..($options.Length-1)]}
if($Case -like 'Side*'){$options+='-TestLateral'}
if($Case -in 'SideTraining','MoonPark','MoonClimb','MoonTour'){$options+='-Parkour'}
if($Film){
    if($Case -notin 'TraverseTest','MoonPark','MoonChase','MoonHigh' -or $Hz -ne 30){throw 'Film erfordert eine unterstützte Strecke bei 30 Hz'}
    $Render=$true
    $options+='-MoonFilm'
}
if($Case -ne 'Main'){$options+="-$Case"}
if($Render){$options=@($options | Where-Object {$_ -ne '-NoSound'})+@('-RenderOffscreen','-windowed','-ResX=1280','-ResY=720')}
else{$options+='-NullRHI'}
$p=Start-Process -FilePath $exe -ArgumentList $options -WindowStyle Hidden -PassThru -WorkingDirectory $root
if(!$p.WaitForExit(480000)){$p.Kill(); throw "Timeout $Case $Hz"}
$lines=Get-Content $log
$lines | Select-String 'LATERAL RESULT|RIDGE RESULT|FAUNA peak|ARROW RESULT|LAB RESULT|HIGH RESULT|HUNT RESULT|CHASE RESULT|MOON RESULT|GLIDE speed|TERRAIN triangles|PROBE samples|WILD 2400|TURN mode|COAST (84|96|102|150|180) |: Error:|Fatal error|Ensure condition failed|Display: FLOW |CAMERA TEST|INPUT TEST|AUDIO TEST|PARK RESULT|CLIMB RESULT|TOUR RESULT|cycle detected' | ForEach-Object {$_.Line}
if($p.ExitCode -ne 0){throw "$Case $Hz failed ($($p.ExitCode))"}
& "$PSScriptRoot/Check.ps1" -LogFile $log -Case $Case
