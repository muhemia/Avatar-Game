@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
if not exist Intermediate mkdir Intermediate
where cl >nul 2>nul
if errorlevel 1 (
  for /f "usebackq tokens=*" %%i in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do call "%%i\VC\Auxiliary\Build\vcvars64.bat"
)
cl /nologo /std:c++20 /EHsc /W4 /utf-8 Tests\Motion.cpp /Fo:Intermediate\Motion.obj /Fe:Intermediate\MotionTest.exe || exit /b 1
Intermediate\MotionTest.exe
exit /b %errorlevel%
