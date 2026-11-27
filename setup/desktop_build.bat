@echo off
setlocal
cd /d "%~dp0.."
where cargo >nul 2>nul || ( echo [formanything] error: Rust not found, run formanything.bat install-desktop & exit /b 1 )
if not exist frontend\node_modules\.bin\tauri.cmd ( call setup\install_frontend.bat || exit /b 1 )
call setup\build_frontend.bat || exit /b 1
call setup\freeze_backend.bat || exit /b 1
if defined FORMANYTHING_CARGO_TARGET set "CARGO_TARGET_DIR=%FORMANYTHING_CARGO_TARGET%"
call frontend\node_modules\.bin\tauri.cmd build %* || exit /b 1
if defined CARGO_TARGET_DIR ( echo [formanything] bundles are in %CARGO_TARGET_DIR%\release\bundle ) else ( echo [formanything] bundles are in src-tauri\target\release\bundle )
exit /b 0
