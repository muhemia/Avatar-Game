# Re-evaluate the exact outputs from a run. Do not silently include old logs with another prefix.
param([string]$Reference='P1',[string]$Local='Proof',[switch]$Ashen)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/..").Path
$dest=if($Ashen -and $Reference -eq 'R2'){"$root/Documentation/Ashen/Revision2"}elseif($Ashen){"$root/Documentation/Ashen"}else{"$root/Documentation"}
New-Item -ItemType Directory -Force $dest | Out-Null
& "$PSScriptRoot/Vergleich.ps1" $Reference
$expected=@(Get-Content "$PSScriptRoot/Referenz15.txt" | ForEach-Object {$_.Split('|')[0]}) + @('MoonLab-30','MoonLab-60','MoonLab-120')
$extra=@('SideMap-60','SideReference-60','SideTraining-60','TraverseTest-30','TraverseTest-60','TraverseTest-120')
$rows=foreach($id in ($expected + $extra)){
    $case,$rate=$id.Split('-')
    $prefix=if($id -in $extra){$Local}else{$Reference}
    $name="$prefix-$id.log"
    $log="$root/Saved/Logs/$name"
    $null=& "$PSScriptRoot/Check.ps1" $log $case
    $lines=Get-Content -LiteralPath $log
    $location=($lines | Select-String '(?:MONDHAIN|MOUNTAIN) Map=' | Select-Object -Last 1).Line
    if(!$location){throw "Unbekannte Karte $name"}
    $result=($lines | Select-String 'LATERAL RESULT|RIDGE RESULT|LAB RESULT|MOON RESULT|(?:FAUNA peak|ARROW RESULT|WILD 2400|HUNT RESULT|HIGH RESULT|CHASE RESULT|TURN mode|COAST 198|FLOW hz|INPUT TEST|PARK RESULT|CLIMB RESULT|TOUR RESULT|BIRD RESULT|FORK RESULT)' | Select-Object -Last 1).Line
    if(!$result){throw "Fehlende Ergebniszeile $name"}
    if($case -eq 'MoonLab' -and ($location -notmatch 'Map=Integration16 Habitat=1 Reference=0' -or $result -notmatch "LAB RESULT flags=8191 hz=$rate anchors=2\b")){throw "Labor abweichend $name"}
    if($case -eq 'TraverseTest' -and $result -notmatch "RIDGE RESULT flags=262143 hz=$rate anchors=4\b"){throw "Traverse abweichend $name"}
    if($id -in $expected -and $case -ne 'MoonLab' -and $location -notmatch 'Map=Entry Habitat=0 Reference=1'){throw "Falsche Referenzkarte $name"}
    if($Ashen -and $case -eq 'TraverseTest' -and !($lines -match 'ASHEN ROUTE rig=1 grip=1 draw=1 slide=1')){throw "Ashen-Kontakte fehlen in $name"}
    [pscustomobject]@{
        Test=$case;Hz=$rate;Karte=($location -split '(?:MONDHAIN|MOUNTAIN) Map=')[-1]
        Grafik= ![bool]($lines -match 'Command Line: .*NullRHI')
        Ergebnis=($result -split 'LogTemp: Display: ')[-1];Datei=$name
    }
}
if($rows.Count -ne 45){throw "Prüfumfang unvollständig"}
$rows | Export-Csv "$dest/Ergebnisse.csv" -Encoding utf8
"PASS $($rows.Count) Protokolle"
$metrics=foreach($id in $extra) {
    $log="$root/Saved/Logs/$Local-$id.log"
    foreach($line in (Get-Content -LiteralPath $log)){
        if($line -match 'LogTemp: Display: ((?:LATERAL trial=|RIDGE t=|MISS t=|ASHEN ).*)$'){"$id $($Matches[1])"}
    }
}
$metrics | Set-Content "$dest/Messwerte.txt" -Encoding utf8
