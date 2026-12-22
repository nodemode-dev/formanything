@echo off
setlocal
cd /d "%~dp0.."
if not "%~1"=="" if /i not "%~1"=="--all" ( echo [formanything] error: unknown option: %~1 ^(clean takes --all^) & exit /b 2 )
for %%p in (frontend\dist backend\build backend\dist-engine src-tauri\target src-tauri\gen src-tauri\engine src-tauri\binaries\formanything-engine-files) do if exist %%p rmdir /s /q %%p
if exist src-tauri\binaries\formanything-engine* del /q src-tauri\binaries\formanything-engine*
if exist build_app.log del /q build_app.log
if /i "%~1"=="--all" (
  if exist frontend\node_modules rmdir /s /q frontend\node_modules
  if exist backend\venv rmdir /s /q backend\venv
)
echo [formanything] clean
exit /b 0
