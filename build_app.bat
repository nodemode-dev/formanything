@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
set "CFG="
set "OPEN=0"
set "CLEAN=0"
set "LOG=%~dp0build_app.log"
:parse
if "%~1"=="" goto parsed
if /i "%~1"=="--no-install" ( shift & goto parse )
if /i "%~1"=="--install" ( shift & goto parse )
if /i "%~1"=="--open" ( set "OPEN=1" & shift & goto parse )
if /i "%~1"=="--clean" ( set "CLEAN=1" & shift & goto parse )
if /i "%~1"=="--config" (
  if "%~2"=="" goto usage
  set CFG=!CFG! --config "%~2"
  shift & shift & goto parse
)
goto usage
:usage
echo build_app.bat [--open] [--clean] [--config FILE]
echo   builds the FormAnything desktop app from this folder, start to finish, logging to build_app.log
echo   --config FILE is passed to tauri build exactly as given
exit /b 2
:parsed
echo [formanything] build_app.bat: the FormAnything desktop build, start to finish > "%LOG%"
call :step "checking the tools"
where node >nul 2>nul || ( call :die "Node 20.19, or 22.12 or newer, is required" & exit /b 1 )
where npm >nul 2>nul || ( call :die "Node 20.19, or 22.12 or newer, is required" & exit /b 1 )
where cargo >nul 2>nul || ( call :die "Rust is required: install it from https://rustup.rs" & exit /b 1 )
set "VCTOOLS="
if exist "%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" for /f "usebackq tokens=*" %%i in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VCTOOLS=%%i"
if not defined VCTOOLS ( call :die "the C++ build tools are missing: install them with Desktop development with C++ from https://visualstudio.microsoft.com/visual-cpp-build-tools/, then build_app.bat again" & exit /b 1 )
where bash >nul 2>nul || ( call :die "Git for Windows is required, its bash freezes the engine: https://git-scm.com/download/win" & exit /b 1 )
where py >nul 2>nul || where python >nul 2>nul || ( call :die "Python 3.12 or newer is required" & exit /b 1 )
call :step "installing the engine and the window"
if not exist backend\venv\Scripts\python.exe ( call setup\install_all.bat --lite >> "%LOG%" 2>&1 || ( call :die "the install failed" & exit /b 1 ) )
if not exist frontend\node_modules ( call setup\install_all.bat --lite >> "%LOG%" 2>&1 || ( call :die "the install failed" & exit /b 1 ) )
call :step "installing the desktop packages"
call setup\install_desktop.bat >> "%LOG%" 2>&1 || ( call :die "the desktop packages did not install" & exit /b 1 )
set "CARGO_TARGET_DIR="
set "TARGET=src-tauri\target"
if defined FORMANYTHING_CARGO_TARGET set "CARGO_TARGET_DIR=%FORMANYTHING_CARGO_TARGET%"
if defined FORMANYTHING_CARGO_TARGET set "TARGET=%FORMANYTHING_CARGO_TARGET%"
if "%CLEAN%"=="1" (
  call :step "cleaning earlier builds"
  pushd src-tauri
  cargo clean >> "%LOG%" 2>&1
  popd
  if exist backend\build\pyinstaller rmdir /s /q backend\build\pyinstaller
  if exist backend\dist-engine rmdir /s /q backend\dist-engine
  if exist src-tauri\binaries\formanything-engine-files rmdir /s /q src-tauri\binaries\formanything-engine-files
  if exist src-tauri\binaries\formanything-engine* del /q src-tauri\binaries\formanything-engine*
)
call :step "building the window"
call setup\build_frontend.bat >> "%LOG%" 2>&1 || ( call :die "the window build failed" & exit /b 1 )
call :step "freezing the engine into the app's sidecar"
call setup\freeze_backend.bat >> "%LOG%" 2>&1 || ( call :die "the engine freeze failed" & exit /b 1 )
call :step "building the desktop app (the first build compiles several hundred Rust crates)"
call frontend\node_modules\.bin\tauri.cmd build !CFG! >> "%LOG%" 2>&1 || ( call :die "tauri build failed" & exit /b 1 )
echo [formanything] done. The installers are in %TARGET%\release\bundle
echo [formanything] done. The installers are in %TARGET%\release\bundle >> "%LOG%"
if "%OPEN%"=="1" if exist "%TARGET%\release\formanything.exe" start "" "%TARGET%\release\formanything.exe"
exit /b 0
:step
echo.
echo [formanything] == %~1
echo [formanything] == %~1 >> "%LOG%"
exit /b 0
:die
echo [formanything] error: %~1
echo [formanything] error: %~1 >> "%LOG%"
echo [formanything] the full log is %LOG%
exit /b 1
