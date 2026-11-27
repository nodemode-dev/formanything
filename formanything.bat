@echo off
setlocal
if "%FORMANYTHING_CALLER_DIR%"=="" set "FORMANYTHING_CALLER_DIR=%CD%"
cd /d "%~dp0"
set "CMD=%~1"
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
if /i "%CMD%"=="cli" ( set "SCRIPT=cli" & goto :rest )
if /i "%CMD%"=="mcp" ( set "SCRIPT=mcp" & goto :rest )
if /i "%CMD%"=="agents" ( set "SCRIPT=agents" & goto :rest )
if /i "%CMD%"=="claude" ( set "SCRIPT=claude" & goto :rest )
if /i "%CMD%"=="codex" ( set "SCRIPT=codex" & goto :rest )
if /i "%CMD%"=="cursor" ( set "SCRIPT=cursor" & goto :rest )
if /i "%CMD%"=="antigravity" ( set "SCRIPT=antigravity" & goto :rest )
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
:rest
shift
set "REST="
:rest_more
if "%~1"=="" goto :rest_run
set REST=%REST% %1
shift
goto :rest_more
:rest_run
call setup\%SCRIPT%.bat %REST%
exit /b %ERRORLEVEL%
:version
for /f "tokens=2 delims='" %%v in ('findstr /b /c:"export const VERSION" frontend\src\version.ts') do echo FormAnything %%v
exit /b 0
:usage
echo formanything.bat [command]
echo   boot ^| install [--lite] ^| install-desktop ^| backend ^| frontend ^| build ^| serve ^| freeze
echo   desktop dev ^| desktop build [--config FILE] ^| cli ... ^| mcp ^| agents sync^|check^|install^|status ^| claude ^| doctor ^| clean [--all] ^| version ^| help
exit /b 0
