# Pictures of the forest at several hours. Example: Tests\Tageszeiten.ps1 -Stunden 6.3,12.5 -Blicke Start+Hochweg
param([double[]]$Stunden=@(22,6.3,12.5,18.3),[string]$Blicke='Start+Uebersicht+Hochweg+Fall',[string]$Map='/Game/Maps/Leuchtwald',[int]$Width=1600,[int]$Height=900)
$root=(Resolve-Path "$PSScriptRoot/..").Path
foreach($h in $Stunden){
    $n=$h.ToString([Globalization.CultureInfo]::InvariantCulture)
    & "$PSScriptRoot\Lauf.ps1" WaldBlicke 'BLICKE DONE' -Show 'BLICK|TAGESLAUF' -Width $Width -Height $Height -Map $Map -Tag "Tag$n" -Sekunden 900 -Extra "-Stunde=$n -Blicke=$Blicke"
    $d="$root\Saved\Tag\$n"; New-Item -ItemType Directory -Force $d | Out-Null; Move-Item "$root\Saved\Screenshots\WindowsEditor\Blick_*.png" $d -Force
}
