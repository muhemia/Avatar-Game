# Runs one command while holding the shared Unreal lock of all project copies. Example: Tools\Wueste\Sperre.ps1 '.\Tools\Wueste\Unreal.ps1 Karte'
# Waits until the folder ..\.unreal-lock is free and no Unreal process runs. Never touches foreign processes or a foreign lock.
param([Parameter(Mandatory=$true)][string]$Befehl,[int]$Warten=9)
Set-Location (Resolve-Path "$PSScriptRoot/../..").Path; $lock=Join-Path (Split-Path (Get-Location) -Parent) '.unreal-lock'; $ende=(Get-Date).AddMinutes($Warten); $mein=$false
while(!$mein){
    $v=Join-Path (Split-Path (Get-Location) -Parent) '.unreal-vorrang'; $vorrang=(Test-Path $v) -and !(Test-Path (Join-Path $v 'Mondhain_V1_Wueste'))   # another thread goes first, unless a file in it names this folder
    if(!$vorrang -and !(Get-Process UnrealEditor,UnrealEditor-Cmd,Mondhain_V1 -ErrorAction SilentlyContinue)){ try{ New-Item -ItemType Directory $lock -ErrorAction Stop | Out-Null; $mein=$true; 'wueste' | Set-Content (Join-Path $lock 'wer.txt') }catch{} }
    if(!$mein){ if((Get-Date) -gt $ende){ 'BELEGT'; exit 3 }; Start-Sleep -Milliseconds 400 }
}
$t=Get-Date; try{ Invoke-Expression $Befehl }finally{ Remove-Item $lock -Recurse -Force; 'Dauer {0:N0} s' -f ((Get-Date)-$t).TotalSeconds }
