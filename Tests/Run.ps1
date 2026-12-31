# From the project root, after the editor development build.
$ErrorActionPreference='Stop'
& "$PSScriptRoot/Motion.cmd"
if($LASTEXITCODE){throw 'Motion.cpp'}
foreach($rate in 30,60,120){
    & "$PSScriptRoot/Replay.ps1" Main $rate
    & "$PSScriptRoot/Replay.ps1" MoonFlow $rate
    & "$PSScriptRoot/Replay.ps1" MoonPark $rate
    & "$PSScriptRoot/Replay.ps1" MoonClimb $rate
}
foreach($test in 'MoonControl','MoonGround','MoonWall','MoonLanes','MoonArt','MoonTurn','AshBrake','MoonWild','MoonBow','MoonMenu'){
    & "$PSScriptRoot/Replay.ps1" $test -Render:($test -in 'MoonMenu','MoonBow')
}

& "$PSScriptRoot/Replay.ps1" MoonTour 30

foreach($rate in 30,60,120){ & "$PSScriptRoot/Replay.ps1" MoonArrow $rate }
& "$PSScriptRoot/Replay.ps1" MoonFauna 60 -Render

& "$PSScriptRoot/Replay.ps1" MoonHunt 60 -Render
foreach($rate in 30,60,120){
    & "$PSScriptRoot/Replay.ps1" MoonChase $rate
    & "$PSScriptRoot/Replay.ps1" MoonHigh $rate
}

& "$PSScriptRoot/Replay.ps1" MoonFork 60
& "$PSScriptRoot/Replay.ps1" MoonBird 60 -Render

foreach($rate in 30,60,120){ & "$PSScriptRoot/Replay.ps1" MoonLab $rate -Render:($rate -eq 60) }
