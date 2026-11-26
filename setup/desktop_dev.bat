@echo off
setlocal
cd /d "%~dp0.."
where cargo >nul 2>nul || ( echo [formanything] error: Rust not found, run formanything.bat install-desktop & exit /b 1 )
if not exist frontend\node_modules\.bin\tauri.cmd ( call setup\install_frontend.bat || exit /b 1 )
if not exist src-tauri\binaries\formanything-engine-*.exe ( call setup\freeze_backend.bat || exit /b 1 )
call setup\boot_all.bat
call frontend\node_modules\.bin\tauri.cmd dev --no-dev-server-wait %*
exit /b %ERRORLEVEL%
