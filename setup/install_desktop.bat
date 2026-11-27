@echo off
setlocal
cd /d "%~dp0.."
if not exist backend\venv\Scripts\activate.bat ( call setup\install_backend.bat || exit /b 1 )
call backend\venv\Scripts\activate.bat
if exist backend\requirements_desktop.txt ( python -m pip install -q -r backend\requirements_desktop.txt || exit /b 1 ) else ( python -m pip install -q pyinstaller==6.22.3 || exit /b 1 )
where cargo >nul 2>nul || ( echo [formanything] Rust is not installed, get it from https://rustup.rs then run formanything.bat install-desktop again & exit /b 1 )
set "VCTOOLS="
if exist "%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" for /f "usebackq tokens=*" %%i in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VCTOOLS=%%i"
if not defined VCTOOLS echo [formanything] warning: the C++ build tools were not found; a desktop build needs them with Desktop development with C++: https://visualstudio.microsoft.com/visual-cpp-build-tools/
if not exist frontend\node_modules\.bin\tauri.cmd ( call setup\install_frontend.bat || exit /b 1 )
echo [formanything] desktop toolchain ready
exit /b 0
