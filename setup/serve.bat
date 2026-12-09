@echo off
setlocal
cd /d "%~dp0.."
if not exist backend\venv\Scripts\python.exe ( echo [formanything] engine venv missing, run formanything.bat install & exit /b 1 )
if not exist frontend\dist\index.html ( call setup\build_frontend.bat || exit /b 1 )
if "%FORMANYTHING_PORT%"=="" set "FORMANYTHING_PORT=8269"
for /f %%i in ('powershell -NoProfile -Command "[guid]::NewGuid().ToString('N')+[guid]::NewGuid().ToString('N')"') do set "FORMANYTHING_WINDOW_CLAIM=%%i"
echo [formanything] open http://127.0.0.1:%FORMANYTHING_PORT%/#claim=%FORMANYTHING_WINDOW_CLAIM% (once; the window keeps its key on reload)
set "FORMANYTHING_RELOAD=0"
call backend\boot_backend.bat
exit /b %ERRORLEVEL%
