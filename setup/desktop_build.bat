@echo off
setlocal
cd /d "%~dp0.."
where cargo >nul 2>nul || ( echo [formanything] error: Rust not found, run formanything.bat install-desktop & exit /b 1 )
if not exist frontend\node_modules\.bin\tauri.cmd ( call setup\install_frontend.bat || exit /b 1 )
call setup\build_frontend.bat || exit /b 1
call setup\freeze_backend.bat || exit /b 1
call frontend\node_modules\.bin\tauri.cmd build %* || exit /b 1
echo [formanything] bundles are in src-tauri\target\release\bundle
exit /b 0
