# Tests the desert, one Unreal at a time. Every step takes the shared lock on its own, so other threads get their turn in between.
# -Bauen compiles first, -Karte 'args of Neu.ps1' rebuilds the map. -Was: Bilder, Wege, Savanne, Jagden, Reise, Wechsel. -Zeit sets the hour for the pictures.
param([switch]$Bauen,[string]$Karte="",[string[]]$Was=@('Bilder','Wege','Savanne','Jagden','Reise','Wechsel'),[int]$Hz=60,[string]$Zeit='10.5',[string]$Bilder='',[string]$Held='1')
Set-Location (Resolve-Path "$PSScriptRoot/../..").Path; $sperre='.\Tools\Wueste\Sperre.ps1'; $k='-Map /Game/Maps/Wueste'
function Lauf($text){ "== $text"; for($n=0;$n -lt 9;$n++){ try{ & $sperre $text -Warten 300; return }catch{ if("$_" -ne 'Vorrang'){ "FEHLER $_"; return }; 'Vorrang, neuer Versuch' } } }
if($Bauen){ cmd /c "`"$((Get-Location).Path)\Start_Windows.cmd`" -BuildOnly" | Out-Null; if($LASTEXITCODE){ Select-String 'error' Build-Windows.log | Select-Object -First 12 | ForEach-Object Line; exit 1 }; 'Bau ok' }
if($Karte){ Lauf ".\Tools\Wueste\Neu.ps1 -Bilder keine $Karte" }
if($Was -contains 'Bilder'){ Lauf ".\Tests\Lauf.ps1 WaldBlicke 'BLICKE DONE' -Show 'BLICK' -Width 1600 -Height 900 $k -Tag Bild -Extra '-Held=$Held -Stunde=$Zeit -Blickdatei=`"$((Get-Location).Path)\Tests\Wuestenblicke.txt`" $(if($Bilder){"-Blicke=$Bilder"})'" }
if($Was -contains 'Wege'){ foreach($w in 'M','R'){ Lauf ".\Tests\Lauf.ps1 WaldLauf 'WALD RESULT line=$w.*PASS' -Show 'WALD RESULT|WRONG' -NoRender -Hz $Hz $k -Tag Weg$w -Extra '-Weg=$w -Held=$Held'" } }
if($Was -contains 'Savanne'){ Lauf ".\Tests\Lauf.ps1 Savanne 'SAVANNE RESULT 6 von 6' -Show 'SAVANNE' -NoRender -Hz $Hz $k -Extra '-Held=$Held'" }
if($Was -contains 'Jagden'){ Lauf ".\Tests\Lauf.ps1 Jagd 'JAGD RESULT flags=511' -Show 'JAGD (BILANZ|RESULT)' -NoRender -Hz $Hz $k -Extra '-Wald -Held=$Held'"; foreach($n in 1,2){ Lauf ".\Tests\Lauf.ps1 JagdTier 'TIERJAGD RESULT tier=$n flags=511' -Show 'TIERJAGD (BILANZ|RESULT)' -NoRender -Hz $Hz $k -Tag Tier$n -Extra '-Tier=$n -Held=$Held'" } }
if($Was -contains 'Reise'){ Lauf ".\Tests\Lauf.ps1 ReiseLauf 'REISE RESULT flags=4095' -Show 'REISE (RESULT|LEHRE|SCHUSS)' -NoRender -Hz $Hz $k -Extra '-Reise -Held=1'" }
if($Was -contains 'Wechsel'){ Lauf ".\Tests\Lauf.ps1 Wechsel 'WECHSEL RESULT flags=7' -Show 'WECHSEL' -NoRender -Hz $Hz -Map /Game/Maps/Leuchtwald -Extra '-Reise -Held=1'" }
if($Was -contains 'Wald'){ $w='-Map /Game/Maps/Leuchtwald'   # the forest must play as before
    Lauf ".\Tests\Lauf.ps1 ReiseLauf 'REISE RESULT flags=4095' -Show 'REISE RESULT|LEHRE' -NoRender -Hz $Hz $w -Tag Wald -Extra '-Reise -Held=0'"
    Lauf ".\Tests\Lauf.ps1 WaldLauf 'WALD RESULT line=M.*PASS' -Show 'WALD RESULT|WRONG' -NoRender -Hz $Hz $w -Tag Wald -Extra '-Weg=M'"
    Lauf ".\Tests\Lauf.ps1 Jagd 'JAGD RESULT flags=511' -Show 'JAGD (BILANZ|RESULT)' -NoRender -Hz $Hz $w -Tag Wald -Extra '-Wald'"
    foreach($n in 1,2){ Lauf ".\Tests\Lauf.ps1 JagdTier 'TIERJAGD RESULT tier=$n flags=511' -Show 'TIERJAGD (BILANZ|RESULT)' -NoRender -Hz $Hz $w -Tag Wald$n -Extra '-Tier=$n'" } }
