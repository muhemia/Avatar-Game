@echo off
setlocal EnableExtensions DisableDelayedExpansion
title Mondhain - Leuchtwald
cd /d "%~dp0" || exit /b 1
set "GAME=%~dp0Mondhain_V1.uproject"
if not exist "%GAME%" goto unpack
if not exist "%~dp0Source\Mondhain_V1Editor.Target.cs" goto unpack
set "ACTION=%~1"
set "UE=%~1"
set "MAPOPTION="
if /i "%ACTION%"=="-Labor" set "UE="
if /i "%ACTION%"=="-Labor" set "MAPOPTION=/Game/Integration16"
if /i "%ACTION%"=="-Traverse" set "UE="
if /i "%ACTION%"=="-Traverse" set "MAPOPTION=/Game/Maps/Traverse"
if /i "%ACTION%"=="-Parkour" set "UE="
if /i "%ACTION%"=="-Parkour" set "MAPOPTION=/Engine/Maps/Entry -Parkour -Reference16"
if /i "%ACTION%"=="-BuildOnly" set "UE="
if /i "%ACTION%"=="-Starttest" set "UE="
if not "%~2"=="" set "ACTION=%~2"
if defined UE goto check
set "UE=%ProgramFiles%\Epic Games\UE_5.9"
if exist "%UE%\Engine\Build\BatchFiles\Build.bat" goto check
set "UE=%USERPROFILE%\Epic Games\UE_5.9"
if exist "%UE%\Engine\Build\BatchFiles\Build.bat" goto check
for /f "tokens=2,*" %%a in ('reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine\5.9" /v InstalledDirectory 2^>nul') do set "UE=%%b"
if exist "%UE%\Engine\Build\BatchFiles\Build.bat" goto check
set "UE="
echo Unreal Engine 5.9 wurde nicht am Standardort gefunden.
echo Gib den Installationsordner an, zum Beispiel D:\Epic Games\UE_5.9
set /p "UE=Ordner: "
if not defined UE goto noengine
set "UE=%UE:"=%"

:check
set "BUILD=%UE%\Engine\Build\BatchFiles\Build.bat"
set "EDITOR=%UE%\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%BUILD%" goto noengine
if not exist "%EDITOR%" goto noengine
echo [1/2] Kompiliere Mondhain_V1 mit der installierten Unreal Engine.
echo Bei einem Fehler siehe Build-Windows.log im Projektordner.
echo Der erste Build kann mehrere Minuten dauern.
call "%BUILD%" Mondhain_V1Editor Win64 Development -Project="%GAME%" -WaitMutex -NoHotReloadFromIDE > "%~dp0Build-Windows.log" 2>&1
if errorlevel 1 goto failed
if /i "%ACTION%"=="-BuildOnly" exit /b 0
echo [2/2] Starte Mondhain_V1. Beim ersten Start werden Shader erstellt.
if /i "%ACTION%"=="-Starttest" goto smoke
start "" "%EDITOR%" "%GAME%" %MAPOPTION% -game -windowed -ResX=1280 -ResY=720
if errorlevel 1 goto failed
exit /b 0

:smoke
"%EDITOR%" "%GAME%" -game -windowed -ResX=1280 -ResY=720 -RenderOffscreen -unattended -MoonTest -MoonMenu -UseFixedTimeStep -fps=60 -abslog="%~dp0Saved\Logs\Starttest.log"
if errorlevel 1 exit /b 1
findstr /c:"flags=7 shots=0 hits=0 claimed=0" "%~dp0Saved\Logs\Starttest.log" >nul
exit /b %errorlevel%

:unpack
echo Bitte das gesamte ZIP entpacken und danach die Startdatei im Projektordner aufrufen.
goto error
:noengine
echo Unreal Engine 5.9 fehlt oder der Ordner stimmt nicht. Bitte lies START_HIER.md.
goto error
:failed
if exist "%~dp0Build-Windows.log" type "%~dp0Build-Windows.log"
echo Build oder Start fehlgeschlagen. Bitte die erste Fehlermeldung im Log pruefen.
:error
if /i not "%ACTION%"=="-BuildOnly" pause
exit /b 1
