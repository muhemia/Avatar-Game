param([string]$LogFile="$PSScriptRoot/../Saved/Logs/AshenRun.log")
$ErrorActionPreference='Stop'
$rows=@(foreach($line in (Get-Content -LiteralPath $LogFile)){
    if($line -match 'ASHEN STRIDE (.*)$'){
        $c=$Matches[1].Trim().Split(' ')
        if($c.Count -ne 13){throw "Ungültige Messung $line"}
        [pscustomobject]@{
            Frame=[int]$c[0]; X=[double]$c[1]; Speed=[double]$c[2]; Phase=[double]$c[3]
            Hip=[double]$c[4]; Head=[double]$c[5]
            BallX=@([double]$c[6],[double]$c[8]); BallZ=@([double]$c[7],[double]$c[9])
            PalmX=@([double]$c[10],[double]$c[11])
        }
    }
})
if($rows.Count -ne 330 -or !(Select-String 'ASHEN SPRINT flags=7' $LogFile -Quiet)){throw "Sprintstrecke unvollständig"}
foreach($span in @(@('Lauf',69,150),@('Sprint',250,322))){
    $name,$lo,$hi=$span
    $take=@($rows|Where-Object {$_.Frame -ge $lo -and $_.Frame -le $hi})
    $foot=@(0,0)
    $slip=@()
    $cycles=0
    $opposite=0
    $hits=0
    for($i=1;$i -lt $take.Count;$i++){
        $curr=$take[$i]
        $last=$take[$i-1]
        if($curr.Phase -lt $last.Phase){$cycles++}
        foreach($k in 0,1){
            # Only compare consecutive samples with the forefoot planted, not the toe roll.
            if($curr.BallZ[$k] -le -108.4 -and $last.BallZ[$k] -le -108.4){
                $foot[$k]++
                $slip+=[math]::Abs($curr.X+$curr.BallX[$k]-$last.X-$last.BallX[$k])
            }
            if($curr.BallZ[$k] -le -108.4 -and $last.BallZ[$k] -gt -108.4){
                $hits++
                if($curr.PalmX[1-$k] -gt $curr.PalmX[$k]){$opposite++}
            }
        }
    }
    $height=$take.Hip|Measure-Object -Maximum -Minimum
    $range=$slip|Measure-Object -Average -Maximum
    $freq=($cycles+$take[-1].Phase-$take[0].Phase)*60/($take.Count-1)
    $tempo=($take.Speed|Measure-Object -Average).Average
    "$name | Frames $lo-$hi | $([math]::Round($tempo*0.036,1)) km/h | $([math]::Round($freq*2,2)) Schritte/s | Beckenhub $([math]::Round($height.Maximum-$height.Minimum,2)) cm"
    "Stützpaare L/R $($foot[0])/$($foot[1]) | Versatz in Laufrichtung pro Schritt der Simulation im Mittel $([math]::Round($range.Average,2)) cm, maximal $([math]::Round($range.Maximum,2)) cm | Gegenarm vorne $opposite/$hits"
    if($hits -lt 3 -or $opposite -ne $hits -or $foot[0] -lt 1 -or $foot[1] -lt 1 -or $range.Maximum -gt 2.0){throw "Standphase oder Gegenarm abweichend bei $name"}
}
