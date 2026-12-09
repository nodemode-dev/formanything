@echo off
setlocal
cd /d "%~dp0.."
if not exist backend\venv\Scripts\python.exe ( call setup\install_all.bat || exit /b 1 )
if not exist frontend\node_modules ( call setup\install_all.bat || exit /b 1 )
for /f %%i in ('powershell -NoProfile -Command "[guid]::NewGuid().ToString('N')+[guid]::NewGuid().ToString('N')"') do set "FORMANYTHING_WINDOW_CLAIM=%%i"
start "FormAnything engine" cmd /k "cd /d %cd% && setup\boot_backend.bat"
set "CLAIM_SHOWN=%FORMANYTHING_WINDOW_CLAIM%"
set "FORMANYTHING_WINDOW_CLAIM="
start "FormAnything window" cmd /k "cd /d %cd% && setup\boot_frontend.bat"
echo [formanything] window http://localhost:6269/#claim=%CLAIM_SHOWN% (open this address once; the window keeps its key on reload) and engine http://127.0.0.1:8269
exit /b 0
