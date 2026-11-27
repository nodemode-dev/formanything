@echo off
setlocal EnableExtensions DisableDelayedExpansion
if not defined FORMANYTHING_CALLER_DIR set "FORMANYTHING_CALLER_DIR=%CD%"
cd /d "%~dp0.."
if not exist backend\formanything_engine.py ( echo [formanything] error: backend\formanything_engine.py is missing & exit /b 1 )
if not exist backend\venv\Scripts\python.exe ( echo [formanything] engine venv missing, run formanything.bat install & exit /b 1 )
backend\venv\Scripts\python.exe backend\formanything_engine.py cli %*
exit /b %ERRORLEVEL%
