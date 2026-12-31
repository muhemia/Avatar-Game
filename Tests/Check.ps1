param([Parameter(Mandatory=$true)][string]$LogFile,[Parameter(Mandatory=$true)][string]$Case)
$ErrorActionPreference="Stop"
$log=Get-Content -LiteralPath $LogFile -Raw
function Assert-ReplayPattern([string]$Pattern) {
    if($log -notmatch $Pattern){throw "$LogFile - Sollwert fehlt ($Pattern)"}
}
if($log -match 'Fatal error|Ensure condition failed|: Error:|cycle detected'){throw "Unreal-Fehler in $LogFile"}
$flags=@{Main=127;MoonGround=32;MoonWall=47;MoonLanes=4064;MoonArt=1023;MoonMenu=7;MoonBow=3}
if($flags.ContainsKey($Case)){Assert-ReplayPattern "MOON RESULT .* flags=$($flags[$Case]) "}
if($Case -in 'Main','MoonGround'){
    if($log -notmatch 'MOON RESULT frame=\d+ x=(\d+)' -or [int]$Matches[1] -le 9400){throw "Ziel verfehlt in $LogFile"}
    if($log -notmatch 'GLIDE speed-in=([\d.]+) speed-out=([\d.]+)' -or [double]$Matches[2]+.1 -lt [double]$Matches[1]){throw "Slide in $LogFile"}
}
switch($Case) {
    'SideMap' {Assert-ReplayPattern 'LATERAL RESULT flags=4095 mode=Traverse'}
    'SideTraining' {Assert-ReplayPattern 'LATERAL RESULT flags=4095 mode=Training'}
    'SideReference' {Assert-ReplayPattern 'LATERAL RESULT flags=4095 mode=Reference'}
    'TraverseTest' {
        Assert-ReplayPattern 'RIDGE RESULT flags=262143 hz=(30|60|120) anchors=4'
        Assert-ReplayPattern '(?:MONDHAIN|MOUNTAIN) Map=.*Traverse Habitat=1 Reference=0'
    }
    'MoonLab' {Assert-ReplayPattern 'LAB RESULT flags=8191 '}
    'MoonHunt' {Assert-ReplayPattern 'HUNT RESULT flags=127 '}
    'MoonChase' {Assert-ReplayPattern 'CHASE RESULT flags=255 shots=1'}
    'MoonBird' {Assert-ReplayPattern 'BIRD RESULT flags=3'}
    'MoonFork' {Assert-ReplayPattern 'FORK RESULT flags=15'}
    'MoonHigh' {Assert-ReplayPattern 'HIGH RESULT flags=511 shots=1'}
    'MoonFauna' {Assert-ReplayPattern 'FAUNA peak=.* flags=262143'}
    'MoonArrow' {Assert-ReplayPattern 'ARROW RESULT flags=255'}
    'MoonTour'    {Assert-ReplayPattern 'TOUR RESULT hz=\d+ finish=1 flags=255 '}
    'MoonClimb'   {Assert-ReplayPattern 'CLIMB RESULT hz=\d+ flags=16777215\b'}
    'MoonPark'    {Assert-ReplayPattern 'PARK RESULT hz=\d+ flags=65535 combo=63 checks=31 '}
    'MoonFlow'    {Assert-ReplayPattern 'FLOW hz=\d+ brake-cm=[\d.]+ flags=2047\b'}
    'MoonControl' {Assert-ReplayPattern 'INPUT TEST flags=2047\b'}
    'MoonBow'     {Assert-ReplayPattern 'MOON RESULT .* shots=1 hits=1 claimed=1'}
    'MoonWild'    {Assert-ReplayPattern 'WILD 2400 .* flags=15\b'}
    'MoonLanes'   {Assert-ReplayPattern 'TERRAIN triangles sampled=1296 errors=0\b'}
    'MoonMenu'    {Assert-ReplayPattern 'AUDIO TEST sliders=1 assets=1 loop=1'}
    'MoonTurn'    {
        $yaw=@{}
        foreach($row in [regex]::Matches($log,'TURN mode=(\d) yaw=([\d.]+)')){
            $yaw[$row.Groups[1].Value]=[double]$row.Groups[2].Value
        }
        if($yaw.Count -ne 3 -or $yaw['0'] -le $yaw['1'] -or $yaw['1'] -le $yaw['2']){throw "Lenkprofile in $LogFile"}
    }
    'AshBrake'    {
        Assert-ReplayPattern 'COAST 96 ([\d.]+) .*(?s:.*?)COAST 150 \1 '
        Assert-ReplayPattern 'COAST 198 0\.0 '
    }
}
Write-Output "PASS $Case ($LogFile)"



