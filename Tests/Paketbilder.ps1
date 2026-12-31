# Pictures of the packaged test version, one after the other because two would not fit into 8 GB of video memory, each with a Saved folder of its own. Result in Saved\Paketbilder\<name>. Frame times are not valid here, see Paketzeit.ps1.
# Example: Tests\Paketbilder.ps1 -Nur 'Savanne|Spuer'
param([string]$Nur='.',[int]$Zugleich=1)
$root=(Resolve-Path "$PSScriptRoot/..").Path; $w='/Game/Maps/Leuchtwald'; $d='/Game/Maps/Wueste'; $b='/Game/Maps/Violettgrat'
$sav="-Held=1 -Blickdatei=`"`"$root/Tests/Wuestenblicke.txt`"`""
$runs=@(
 @('Wald','WaldBlicke','BLICKE DONE',$w,"-Held=0 -Blickdatei=`"`"$root/Tests/Waldblicke.txt`"`""),
 @('Savanne','WaldBlicke','BLICKE DONE',$d,$sav),
 @('Berge','WaldBlicke','BLICKE DONE',$b,"-Held=2 -Blickdatei=`"`"$root/Tests/Bergblicke.txt`"`""),
 @('SavanneMorgen','WaldBlicke','BLICKE DONE',$d,"$sav -Stunde=6.2 -Blicke=Spiel+Schraeg+Start+Oase+Kurve+Gnu1+Katze1+Gras"),
 @('SavanneAbend','WaldBlicke','BLICKE DONE',$d,"$sav -Stunde=18.4 -Blicke=Spiel+Schraeg+Start+Oase+Gerade+Gnu1+Katze1+Gras"),
 @('SavanneNacht','WaldBlicke','BLICKE DONE',$d,"$sav -Stunde=22 -Blicke=Spiel+Schraeg+Start+Oase+Gerade+Gnu1+Katze1+Gras"),
 @('SpuerWald','Spuersinn','SPUER RESULT 12 von 12',$w,'-Held=0'),@('SpuerSavanne','Spuersinn','SPUER RESULT 12 von 12',$d,'-Held=1'),@('SpuerBerge','Spuersinn','SPUER RESULT 12 von 12',$b,'-Held=2'),
 @('ReiseWald','ReiseLauf','REISE RESULT flags=4095',$w,'-Reise -Held=0'),@('ReiseSavanne','ReiseLauf','REISE RESULT flags=4095',$d,'-Reise -Held=1'),@('ReiseBerge','ReiseLauf','REISE RESULT flags=4095',$b,'-Reise -Held=2'),
 @('LaufSavanne','Savanne','SAVANNE RESULT 6 von 6',$d,'-Held=1'),@('Klettern','WaldLauf','STEIGEN RESULT.*PASS',$b,'-Bergsteigen -Held=2 -Richtungen=1'),@('Gemse','WaldLauf','GEMSE RESULT.*PASS',$b,'-Bergsteigen -Gemse -Held=2'))
$runs=@($runs | Where-Object {$_[0] -match $Nur}); $fail=0; $jobs=@()
foreach($r in $runs){
 while(@($jobs | Where-Object State -eq 'Running').Count -ge $Zugleich){Start-Sleep -Milliseconds 400}
 $jobs+=Start-Job -Name $r[0] -ArgumentList $root,$r -ScriptBlock {param($root,$r)
  & "$root/Tests/Lauf.ps1" $r[1] $r[2] -Show 'RESULT|DONE' -Width 1600 -Height 900 -Map $r[3] -Extra "$($r[4]) -saveddirsuffix=$($r[0])" -Tag "Bild-$($r[0])" -Sekunden 600 -Paket}
}
foreach($j in $jobs){$j | Wait-Job | Out-Null; $o=Receive-Job $j -ErrorAction SilentlyContinue -ErrorVariable e
 $to="$root\Saved\Paketbilder\$($j.Name)"; New-Item -ItemType Directory -Force $to | Out-Null
 $n=@(Get-ChildItem "$root\Windows\Probe\Mondhain_V1\Saved_$($j.Name)" -Recurse -Filter *.png -ErrorAction SilentlyContinue | Move-Item -Destination $to -Force -PassThru).Count
 "$($j.Name) $n Bilder $($o | Select-Object -Last 1)"; if($j.State -eq 'Failed' -or $e){$fail++; "FAIL $($j.Name) $($j.ChildJobs[0].JobStateInfo.Reason.Message)"}; Remove-Job $j}
if($fail){"$fail von $($runs.Count) nicht bestanden"; exit 1}; "ALLE $($runs.Count) BESTANDEN"
