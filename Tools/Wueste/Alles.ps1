# Whole savanna in one go while holding the lock: animals, voices, shapes, map, pictures. Call it through Tools\Wueste\Sperre.ps1.
param([switch]$Wild,[switch]$Klang,[string]$Teile='',[string]$Bilder='')
$t=Get-Date; $z={"{0:N0} s $args" -f ((Get-Date)-$t).TotalSeconds}
if($Wild){ .\Tools\Wueste\Unreal.ps1 Wildimport | Select-String 'Error|Fatal|MESH|DONE|exit'; & $z Tiere }
if($Klang){ .\Tools\Wueste\Unreal.ps1 Wildklangimport -Extra '-KlangImport' | Select-String 'Error|Fatal|KLANG|exit'; & $z Klang }
.\Tools\Wueste\Neu.ps1 -Teile $Teile -Bilder $(if($Bilder){$Bilder}else{'keine'})
