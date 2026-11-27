@echo off
setlocal EnableExtensions DisableDelayedExpansion
if not defined FORMANYTHING_CALLER_DIR set "FORMANYTHING_CALLER_DIR=%CD%"
cd /d "%~dp0.."
set "PYEXE=python"
if exist backend\venv\Scripts\python.exe set "PYEXE=backend\venv\Scripts\python.exe"
"%PYEXE%" setup\agents.py launch antigravity %*
exit /b %ERRORLEVEL%
