@echo off
setlocal
cd /d "%~dp0.."
if not exist frontend\node_modules ( call setup\install_frontend.bat || exit /b 1 )
cd frontend
call npm run build || exit /b 1
echo [formanything] built frontend\dist
exit /b 0
