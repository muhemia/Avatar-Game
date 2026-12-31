# Compiles this folder, never at the same time as an Unreal of the same folder: a start during a build hangs.
$root=(Resolve-Path "$PSScriptRoot/..").Path; $flag="$root\Saved\baut"; New-Item -ItemType Directory -Force $flag | Out-Null
try{
    $own=Get-CimInstance Win32_Process -Filter "Name like 'UnrealEditor%'" | Where-Object { $_.CommandLine -like "*$(Split-Path $root -Leaf)*" }
    if($own){ throw 'Unreal dieses Ordners laeuft noch' }
    & "$root\Start_Windows.cmd" -BuildOnly | Out-Null; $code=$LASTEXITCODE
    Select-String -Path "$root\Build-Windows.log" -Pattern ': error|: warning C|Result:' | Select-Object -First 25 | ForEach-Object Line; "exit $code"
}finally{ Remove-Item $flag -Force -ErrorAction SilentlyContinue }
