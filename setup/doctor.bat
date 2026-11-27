@echo off
setlocal
cd /d "%~dp0.."
set "FAIL=0"
echo [formanything] doctor
where node >nul 2>nul && ( echo   ok     node ) || ( echo   FAIL   node, Node 20.19, or 22.12 or newer, is required: https://nodejs.org & set "FAIL=1" )
where npm >nul 2>nul && ( echo   ok     npm ) || ( echo   FAIL   npm, it comes with Node: https://nodejs.org & set "FAIL=1" )
where py >nul 2>nul && ( echo   ok     python launcher ) || ( where python >nul 2>nul && ( echo   ok     python ) || ( echo   FAIL   Python 3.12 or newer is required: https://www.python.org/downloads/ & set "FAIL=1" ) )
for %%f in (backend\boot_backend.bat backend\requirements.txt backend\formanything_engine.py frontend\package.json frontend\src\version.ts src-tauri\tauri.conf.json kit\tools\formapp.py) do (
  if exist %%f ( echo   ok     %%f ) else ( echo   FAIL   %%f, missing from this checkout & set "FAIL=1" )
)
if exist backend\venv\Scripts\python.exe ( echo   ok     engine venv ) else ( echo   warn   engine venv, run formanything.bat install )
if exist frontend\node_modules ( echo   ok     window packages ) else ( echo   warn   window packages, run formanything.bat install )
if exist backend\venv\Scripts\python.exe ( backend\venv\Scripts\python.exe setup\agents.py check >nul 2>nul && ( echo   ok     agents in step ) || ( echo   warn   agents, run formanything.bat agents check to see what drifted ) )
where claude >nul 2>nul && ( echo   ok     claude ) || ( echo   warn   claude, Claude Code is not installed; the MCP server works without it )
where cargo >nul 2>nul && ( echo   ok     rust for desktop builds ) || ( echo   warn   rust, desktop builds need https://rustup.rs )
set "VCTOOLS="
if exist "%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" for /f "usebackq tokens=*" %%i in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VCTOOLS=%%i"
if defined VCTOOLS ( echo   ok     C++ build tools for desktop builds ) else ( echo   warn   C++ build tools, desktop builds need them with Desktop development with C++: https://visualstudio.microsoft.com/visual-cpp-build-tools/ )
where bash >nul 2>nul && ( echo   ok     bash from Git for Windows, for the engine freeze ) || ( echo   warn   bash, the engine freeze and the desktop build need Git for Windows: https://git-scm.com/download/win )
set "ICONS="
for %%i in (32x32.png 128x128.png 128x128@2x.png icon.icns icon.ico) do if not exist src-tauri\icons\%%i call set "ICONS=%%ICONS%% icons/%%i"
if defined ICONS ( echo   warn   desktop icons, missing from src-tauri:%ICONS%; desktop builds stop until the owner supplies them, see README, Desktop icons ) else ( echo   ok     desktop icons )
if exist backend\venv\Scripts\python.exe ( backend\venv\Scripts\python.exe -c "import PyInstaller" >nul 2>nul && ( echo   ok     pyinstaller for the engine freeze ) || ( echo   warn   pyinstaller, run formanything.bat install-desktop before freeze or desktop build ) )
if "%FAIL%"=="0" ( echo [formanything] ready ) else ( echo [formanything] fix the FAIL lines above )
exit /b %FAIL%
