@echo off
setlocal
cd /d "%~dp0.."
if not "%~1"=="" if /i not "%~1"=="--lite" ( echo [formanything] error: unknown option: %~1 ^(install takes --lite^) & exit /b 2 )
echo [formanything] installing the engine
call setup\install_backend.bat || exit /b 1
echo [formanything] installing the window
call setup\install_frontend.bat || exit /b 1
echo [formanything] done. Boot with formanything.bat, then open http://localhost:6269
exit /b 0
