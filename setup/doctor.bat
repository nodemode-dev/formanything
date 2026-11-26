@echo off
setlocal
cd /d "%~dp0.."
set "FAIL=0"
echo [formanything] doctor
where node >nul 2>nul && ( echo   ok     node ) || ( echo   FAIL   node, Node 20.19, or 22.12 or newer, is required & set "FAIL=1" )
where npm >nul 2>nul && ( echo   ok     npm ) || ( echo   FAIL   npm & set "FAIL=1" )
where py >nul 2>nul && ( echo   ok     python launcher ) || ( where python >nul 2>nul && ( echo   ok     python ) || ( echo   FAIL   Python 3.12 or newer is required & set "FAIL=1" ) )
for %%f in (backend\boot_backend.bat backend\requirements.txt backend\formanything_engine.py frontend\package.json frontend\src\version.ts src-tauri\tauri.conf.json) do (
  if exist %%f ( echo   ok     %%f ) else ( echo   FAIL   %%f, missing from this checkout & set "FAIL=1" )
)
if exist backend\venv\Scripts\python.exe ( echo   ok     engine venv ) else ( echo   warn   engine venv, run formanything.bat install )
if exist frontend\node_modules ( echo   ok     window packages ) else ( echo   warn   window packages, run formanything.bat install )
where cargo >nul 2>nul && ( echo   ok     rust for desktop builds ) || ( echo   warn   rust, desktop builds need https://rustup.rs )
if "%FAIL%"=="0" ( echo [formanything] ready ) else ( echo [formanything] fix the FAIL lines above )
exit /b %FAIL%
