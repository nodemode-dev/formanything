@echo off
setlocal EnableExtensions DisableDelayedExpansion
if not defined FORMANYTHING_CALLER_DIR set "FORMANYTHING_CALLER_DIR=%CD%"
cd /d "%~dp0"
set "CMD=%~1"
if /i "%CMD%"=="cli" goto :engine
if /i "%CMD%"=="mcp" goto :engine
if /i "%CMD%"=="--mcp" goto :engine
if /i "%CMD%"=="run" if /i "%~2"=="mcp" goto :engine
if /i "%CMD%"=="agents" goto :agents
if /i "%CMD%"=="claude" goto :agents
if /i "%CMD%"=="codex" goto :agents
if /i "%CMD%"=="cursor" goto :agents
if /i "%CMD%"=="antigravity" goto :agents
if /i "%CMD%"=="grok" goto :agents
set "ARG=%~2"
if "%CMD%"=="" set "CMD=boot"
if /i "%CMD%"=="boot" ( call setup\boot_all.bat & goto :done )
if /i "%CMD%"=="dev" ( call setup\boot_all.bat & goto :done )
if /i "%CMD%"=="install" ( call setup\install_all.bat %ARG% & goto :done )
if /i "%CMD%"=="install-desktop" ( call setup\install_desktop.bat & goto :done )
if /i "%CMD%"=="backend" ( call setup\boot_backend.bat & goto :done )
if /i "%CMD%"=="frontend" ( call setup\boot_frontend.bat & goto :done )
if /i "%CMD%"=="build" ( call setup\build_frontend.bat & goto :done )
if /i "%CMD%"=="serve" ( call setup\serve.bat & goto :done )
if /i "%CMD%"=="freeze" ( call setup\freeze_backend.bat & goto :done )
if /i "%CMD%"=="desktop" (
  if /i "%ARG%"=="build" ( call setup\desktop_build.bat %3 %4 %5 %6 %7 %8 %9 ) else ( call setup\desktop_dev.bat )
  goto :done
)
if /i "%CMD%"=="doctor" ( call setup\doctor.bat & goto :done )
if /i "%CMD%"=="clean" ( call setup\clean.bat %ARG% & goto :done )
if /i "%CMD%"=="version" ( call :version & goto :done )
if /i "%CMD%"=="--version" ( call :version & goto :done )
if /i "%CMD%"=="help" ( call :usage & exit /b 0 )
if /i "%CMD%"=="--help" ( call :usage & exit /b 0 )
echo [formanything] unknown command: %CMD%
call :usage
exit /b 2
:done
exit /b %ERRORLEVEL%
:engine
set "PYEXE=python"
if exist backend\venv\Scripts\python.exe set "PYEXE=backend\venv\Scripts\python.exe"
if /i "%CMD%"=="cli" if not exist backend\venv\Scripts\python.exe ( echo [formanything] engine venv missing, run formanything.bat install 1>&2 & exit /b 1 )
"%PYEXE%" backend\formanything_engine.py %*
exit /b %ERRORLEVEL%
:agents
set "PYEXE=python"
if exist backend\venv\Scripts\python.exe set "PYEXE=backend\venv\Scripts\python.exe"
"%PYEXE%" setup\agents.py launcher %*
exit /b %ERRORLEVEL%
:version
for /f "tokens=2 delims='" %%v in ('findstr /b /c:"export const VERSION" frontend\src\version.ts') do echo FormAnything %%v
exit /b 0
:usage
echo formanything.bat [command]
echo   boot ^| install [--lite] ^| install-desktop ^| backend ^| frontend ^| build ^| serve ^| freeze
echo   desktop dev ^| desktop build [--config FILE] ^| cli ... ^| run mcp [--check] ^| mcp ^| agents sync^|check^|install^|status ^| doctor ^| clean [--all] ^| version ^| help
echo   claude^|codex^|cursor^|antigravity^|grok [--in ^<folder or project id^>] [args]
echo   a first message for that program: put it in FORMANYTHING_MESSAGE, or in a file named by FORMANYTHING_MESSAGE_FILE, not on this line
exit /b 0
