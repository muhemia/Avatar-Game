# Compiles the game and shows only the errors.
Set-Location (Resolve-Path "$PSScriptRoot/../..").Path; Remove-Item Build-Windows.log -ErrorAction SilentlyContinue
cmd /c "`"$((Get-Location).Path)\Start_Windows.cmd`" -BuildOnly" | Out-Null; $c=$LASTEXITCODE
Select-String 'error C|error LNK|: error|Error:' Build-Windows.log | ForEach-Object Line | Sort-Object -Unique | Select-Object -First 25
Get-Content Build-Windows.log -Tail 2; if($c){exit $c}; 'Bau ok'
