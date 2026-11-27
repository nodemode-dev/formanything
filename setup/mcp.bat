@echo off
setlocal EnableExtensions DisableDelayedExpansion
if not defined FORMANYTHING_CALLER_DIR set "FORMANYTHING_CALLER_DIR=%CD%"
cd /d "%~dp0..\backend"
if not exist formanything_engine.py ( echo [formanything] error: backend\formanything_engine.py is missing 1>&2 & exit /b 1 )
set "PYEXE=python"
if exist venv\Scripts\python.exe set "PYEXE=venv\Scripts\python.exe"
"%PYEXE%" formanything_engine.py mcp %*
exit /b %ERRORLEVEL%
