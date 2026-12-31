# Cuts the three cards for the choice of the hunter from the concept picture and imports them as /Game/Held/T_Bild_*.
# A picture of the figure itself in the forest: Tests\Lauf.ps1 HeldBild 'HELD BILD 1 fertig' -Width 900 -Height 1200 -Map /Game/Maps/Leuchtwald -Extra '-Held=1'
$root=(Resolve-Path "$PSScriptRoot/../..").Path
& "$env:ProgramFiles/Blender Foundation/Blender 5.3/blender.exe" -b --python "$PSScriptRoot/Vorlage.py" | Select-String 'INFO|Error'
& "$PSScriptRoot/Unreal.ps1" Bilder
