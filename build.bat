@echo off
rem Builds the SteamVR driver and the two programs. Needs Visual Studio 2022 (or its Build Tools) with "Desktop development with C++".
rem SteamVR must be closed: it holds on to the driver.
setlocal
cd /d "%~dp0"
set "FIND=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
if not exist "%FIND%" goto missing
set "VS="
for /f "usebackq delims=" %%i in (`"%FIND%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VS=%%i"
if not defined VS goto missing
call "%VS%\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1

for %%d in (build bin driver\bin\win64) do if not exist %%d mkdir %%d
set "HOW=/nologo /std:c++17 /EHsc /O2 /MT /W3 /D_CRT_SECURE_NO_WARNINGS /Isdk /Fobuild\"

cl %HOW% /LD src\driver\*.cpp /Fe:driver\bin\win64\driver_dreamvr.dll /link /IMPLIB:build\driver.lib dxgi.lib || exit /b 1
cl %HOW% src\eyes\*.cpp /Fe:bin\eyes.exe /link sdk\openvr_api.lib d3d11.lib || exit /b 1
cl %HOW% /DNOMINMAX /D_WIN32_WINNT=0x0A00 src\view\*.cpp /Fe:bin\view.exe ^
  /link /SUBSYSTEM:WINDOWS sdk\openvr_api.lib d3d11.lib d3dcompiler.lib user32.lib || exit /b 1
copy /y sdk\openvr_api.dll bin >nul || exit /b 1
echo BUILT
exit /b 0

:missing
echo Visual Studio's C++ tools were not found. Get "Build Tools for Visual Studio 2022" with "Desktop development with C++",
echo or run  python setup.py  without --build: it takes the ready made programs from this version's release.
exit /b 1
