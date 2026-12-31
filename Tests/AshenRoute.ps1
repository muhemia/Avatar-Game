param([string]$Prefix='Ashen2',[switch]$Film)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/..").Path
foreach($hz in 30,60,120){
    & "$PSScriptRoot/Replay.ps1" TraverseTest $hz -Prefix $Prefix -Film:($Film -and $hz -eq 30)
    $log="$root/Saved/Logs/$Prefix-TraverseTest-$hz.log"
    Select-String 'ASHEN (GRIP|DRAW|SLIDE|ROUTE)' $log | ForEach-Object {$_.Line}
    if(!(Select-String 'ASHEN ROUTE rig=1 grip=1 draw=1 slide=1' $log -Quiet)){throw "Kontaktprüfung $hz Hz fehlgeschlagen"}
}
foreach($test in 'SideMap','SideTraining','SideReference'){
    & "$PSScriptRoot/Replay.ps1" $test 60 -Prefix $Prefix
}
