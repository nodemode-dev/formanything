@echo off
setlocal
cd /d "%~dp0.."
if not exist backend\boot_backend.bat ( echo [formanything] error: backend\boot_backend.bat is missing & exit /b 1 )
if not exist backend\venv\Scripts\python.exe ( echo [formanything] engine venv missing, run formanything.bat install & exit /b 1 )
call backend\boot_backend.bat %*
exit /b %ERRORLEVEL%
