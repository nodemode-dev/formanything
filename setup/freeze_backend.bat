@echo off
setlocal
cd /d "%~dp0.."
where bash >nul 2>nul || ( echo [formanything] error: Git for Windows is required, its bash freezes the engine: https://git-scm.com/download/win & exit /b 1 )
bash setup/freeze_backend %*
exit /b %ERRORLEVEL%
