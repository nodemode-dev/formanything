@echo off
setlocal
cd /d "%~dp0.."
if not exist backend\venv\Scripts\python.exe ( call setup\install_all.bat || exit /b 1 )
if not exist frontend\node_modules ( call setup\install_all.bat || exit /b 1 )
start "FormAnything engine" cmd /k "cd /d %cd% && setup\boot_backend.bat"
start "FormAnything window" cmd /k "cd /d %cd% && setup\boot_frontend.bat"
echo [formanything] window http://localhost:6269 and engine http://127.0.0.1:8269
exit /b 0
