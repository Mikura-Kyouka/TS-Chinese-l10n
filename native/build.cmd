@echo off
setlocal
for /f "usebackq tokens=*" %%i in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VSROOT=%%i"
if not defined VSROOT exit /b 1
call "%VSROOT%\VC\Auxiliary\Build\vcvars32.bat" || exit /b 1
set "SRC=%~dp0"
pushd "%SRC%..\local\runtime" || exit /b 1
cl /nologo /std:c++17 /EHsc /W4 /WX /MT /O2 /LD /I. "%SRC%renderer.cpp" /Fe:ts_l10n.dll || exit /b 1
cl /nologo /std:c++17 /EHsc /W4 /WX /MT /O2 /I. "%SRC%check.cpp" ts_l10n.lib /Fe:check.exe || exit /b 1
cl /nologo /std:c++17 /EHsc /W4 /WX /MT /O2 /I. "%SRC%companion.cpp" ts_l10n.lib user32.lib gdi32.lib bcrypt.lib /Fe:briefing.exe || exit /b 1
cl /nologo /std:c++17 /EHsc /W4 /WX /MT /O2 /I. "%SRC%surface_check.cpp" ts_l10n.lib /Fe:surface_check.exe || exit /b 1
cl /nologo /std:c++17 /EHsc /W4 /WX /MT /O2 /I. "%SRC%ddraw_check.cpp" ts_l10n.lib user32.lib /Fe:ddraw_check.exe || exit /b 1
cl /nologo /std:c++17 /EHsc /W4 /WX /MT /O2 /I. "%SRC%routes_check.cpp" ddraw.lib user32.lib /Fe:routes_check.exe /link /manifest:no || exit /b 1
surface_check.exe || exit /b 1
check.exe
set "RESULT=%errorlevel%"
popd
exit /b %RESULT%
