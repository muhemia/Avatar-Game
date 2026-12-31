# Builds the desert in Unreal and renders the views. -Bilder names joined with +, -Teile pieces joined with +. Call it through Tools\Wueste\Sperre.ps1.
param([string]$Teile='',[string]$Bilder='',[switch]$NurLicht,[switch]$NurStoffe,[switch]$OhneStoffe,[switch]$OhneKarte,[switch]$Tiere)
$t=Get-Date; $z={"{0:N0} s $args" -f ((Get-Date)-$t).TotalSeconds}
if(!$NurLicht -and !$OhneStoffe){ .\Tools\Wueste\Unreal.ps1 Stoffe -Extra $(if($NurStoffe){'-nurstoffe'}elseif($Teile){"-teile=$Teile"}else{''}) | Select-String 'Error|Fatal|DONE|exit|Traceback'; & $z Stoffe }
if($Tiere){ .\Tools\Wueste\Unreal.ps1 Import | Select-String 'Error|Fatal|MESH|exit'; & $z Tiere }
if(!$NurStoffe -and !$OhneKarte){ .\Tools\Wueste\Unreal.ps1 Karte -Extra $(if($NurLicht){'-nurlicht'}else{''}); & $z Karte }
if($Bilder -ne 'keine'){ .\Tests\Lauf.ps1 WaldBlicke 'BLICKE DONE' -Show 'BLICK' -Width 1600 -Height 900 -Map /Game/Maps/Wueste -Tag Bild -Extra "-Blickdatei=`"$((Get-Location).Path)\Tests\Wuestenblicke.txt`" $(if($Bilder){"-Blicke=$Bilder"})"; & $z Bilder }
