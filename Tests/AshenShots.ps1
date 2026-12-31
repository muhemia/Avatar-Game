$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/..").Path
$src="$root/Saved/Screenshots/WindowsEditor"
$out="$root/Aufnahmen/Ashen"
$files=[ordered]@{
  'Front'='Ashen61'; 'Blinzeln'='Ashen74'; 'Portraet'='Ashen104'
  'Ruecken'='Ashen137'; 'Profil'='Ashen163'; 'Bogen'='Ashen276'; 'Auszug'='Ashen310'
  'Bogenhand'='Ashen248'; 'Gegenseite'='Ashen294'; 'Zughand'='Ashen266'
  'Lauf'='Run00094'; 'Sprint'='Run00201'
  'Start'='Traverse00027'; 'Aufstieg'='Side00139'; 'Laufwand'='Side00240'
  'Griff'='Side00302'; 'Flugschuss'='Side00360'; 'Slide'='Side00433'
}
foreach($entry in $files.GetEnumerator()){
    if(!(Test-Path -LiteralPath "$src/$($entry.Value).png")){throw $entry.Value}
}
foreach($entry in $files.GetEnumerator()){
    Copy-Item -LiteralPath "$src/$($entry.Value).png" -Destination "$out/$($entry.Key).png"
}
