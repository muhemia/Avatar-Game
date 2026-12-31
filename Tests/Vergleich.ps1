# Compare one recorded telemetry line per original replay, plus all functional checks.
param([string]$Prefix='Test')
$ErrorActionPreference='Stop'
$root=Resolve-Path "$PSScriptRoot/.."
$differences=@()
$count=0
foreach($entry in Get-Content "$PSScriptRoot/Referenz15.txt"){
    $name,$expected=$entry.Split('|',2)
    $log="$root/Saved/Logs/$Prefix-$name.log"
    $null=& "$PSScriptRoot/Check.ps1" $log ($name.Split('-')[0])
    if(!(Select-String -LiteralPath $log -SimpleMatch "Temp: Display: $expected" -Quiet)){
        $differences+=$name
        Write-Output "Abweichung bei $name, erwartet $expected"
    }
    $count++
}
if($count -ne 36 -or $differences.Count){throw "Referenzvergleich unvollständig oder abweichend"}
Write-Output "PASS $count Vergleichsläufe gegen 1.5"
