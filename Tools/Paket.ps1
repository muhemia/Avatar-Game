# Builds the finished Windows version. .\Tools\Paket.ps1 writes Windows\Mondhain (Shipping).
# .\Tools\Paket.ps1 -Probe writes Windows\Probe (Development, understands the -MoonTest replays).
# -OhneKochen reuses the last cooked content after pure code changes.
param([switch]$Probe,[switch]$OhneKochen)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/..").Path
$ue="$env:USERPROFILE\Epic Games\UE_5.9\Engine"
if(!(Test-Path "$ue\Build\BatchFiles\RunUAT.bat")){$ue="$env:ProgramFiles\Epic Games\UE_5.9\Engine"}
$config=if($Probe){'Development'}else{'Shipping'}
$out="$root\Windows\$(if($Probe){'Probe'}else{'Mondhain'})"
$stage="$root\Saved\Paket\$config"
$cook=if($OhneKochen){'-skipcook'}else{'-cook'}
$log="$root\Saved\Logs\Paket-$config.log"
$ErrorActionPreference='Continue'
& "$ue\Build\BatchFiles\RunUAT.bat" BuildCookRun "-project=$root\Mondhain_V1.uproject" -noP4 -unattended -utf8output -platform=Win64 "-clientconfig=$config" -target=Mondhain_V1 -build $cook -stage -pak -iostore -compressed -prereqs -nodebuginfo -package "-stagingdirectory=$stage" *> $log
$code=$LASTEXITCODE
$ErrorActionPreference='Stop'
if($code){Select-String 'Error:|error C|ERROR' $log | Select-Object -Last 20 | ForEach-Object {$_.Line};throw "Paket fehlgeschlagen, siehe $log"}
$src="$stage\Windows"
New-Item -ItemType Directory -Force $out | Out-Null
robocopy $src $out /MIR /XD Saved /XF *.pdb Manifest_*.txt /NFL /NDL /NJH /NJS | Out-Null
if(Test-Path "$out\Mondhain_V1.exe"){Move-Item -Force "$out\Mondhain_V1.exe" "$out\Mondhain.exe"}
Copy-Item "$PSScriptRoot\Liesmich.txt" "$out\Liesmich.txt" -Force
$size=[math]::Round(((Get-ChildItem $out -Recurse -File | Measure-Object Length -Sum).Sum)/1MB)
Write-Output "PAKET $config fertig: $out ($size MB)"
exit 0
