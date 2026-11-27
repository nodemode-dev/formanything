@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0.."
set "PYEXE=python"
if exist backend\venv\Scripts\python.exe set "PYEXE=backend\venv\Scripts\python.exe"
"%PYEXE%" setup\agents.py %*
exit /b %ERRORLEVEL%
