# Rebuilds the forest in Unreal and renders the views. -Bilder names, joined with +
param([string]$Teile='',[string]$Bilder='',[switch]$NurLicht,[switch]$Laeufe)
Set-Location (Resolve-Path "$PSScriptRoot/../..").Path; $t=Get-Date
if(!$NurLicht){ .\Tools\Leuchtwald\Unreal.ps1 Stoffe -Extra $(if($Teile){"-teile=$Teile"}else{''}) | Select-Object -Last 2; "{0:N0} s Stoffe" -f ((Get-Date)-$t).TotalSeconds }
.\Tools\Leuchtwald\Unreal.ps1 Karte -Extra $(if($NurLicht){'-nurlicht'}else{''}) | Select-Object -Last 3; "{0:N0} s Karte" -f ((Get-Date)-$t).TotalSeconds
.\Tools\Tiere\Unreal.ps1 Revier | Select-Object -Last 2
.\Tests\Lauf.ps1 WaldBlicke 'BLICKE DONE' -Show 'BLICK' -Width 1600 -Height 900 -Map /Game/Maps/Leuchtwald -Tag Bild -Extra $(if($Bilder){"-Blicke=$Bilder"}else{''}); "{0:N0} s Bilder" -f ((Get-Date)-$t).TotalSeconds
if($Laeufe){ .\Tests\Wald.ps1 -Raten 60; "{0:N0} s Laeufe" -f ((Get-Date)-$t).TotalSeconds }
