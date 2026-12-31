# Runs one command while holding Avatar_Game\.unreal-lock, so that only one Unreal works on this machine at a time.
# Waits as long as Avatar_Game\.unreal-vorrang exists (another thread goes first, unless it holds a file with the name of this folder) or Tools\Bau.ps1 compiles this folder.
# Example: Tools\Sperre.ps1 { .\Tools\Leuchtwald\Unreal.ps1 Karte }
param([Parameter(Mandatory=$true)][scriptblock]$Befehl,[int]$Minuten=300)
$root=(Resolve-Path "$PSScriptRoot/..").Path; $all=(Resolve-Path "$root/..").Path; $lock="$all\.unreal-lock"; $first="$all\.unreal-vorrang"; $build="$root\Saved\baut"; $end=(Get-Date).AddMinutes($Minuten)
function Test-Frei { (!(Test-Path $first) -or (Test-Path "$first\$(Split-Path $root -Leaf)")) -and !(Test-Path $build) -and !(Get-Process | Where-Object {$_.Name -match '^UnrealEditor|^Mondhain'}) }
while($true){
    # Creating a folder either succeeds or fails, two threads can never both get it.
    if(Test-Frei){ $mine=$false; try{ New-Item -ItemType Directory -Path $lock -ErrorAction Stop | Out-Null; $mine=$true }catch{}
        if($mine){ if(Test-Frei){ break }; Remove-Item $lock -Force } }
    if((Get-Date) -gt $end){ throw 'Unreal bleibt belegt' }
    Start-Sleep -Seconds 5
}
try{ "Sperre {0:HH:mm:ss}" -f (Get-Date); & $Befehl } finally { Remove-Item $lock -Recurse -Force -ErrorAction SilentlyContinue; "Frei {0:HH:mm:ss}" -f (Get-Date) }
