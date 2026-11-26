@echo off
setlocal
cd /d "%~dp0"
if not exist venv\Scripts\python.exe (
  echo [formanything] creating the backend venv
  py -3.12 -m venv venv
  venv\Scripts\python.exe -m pip install -q -r requirements.txt
)
if "%FORMANYTHING_HOST%"=="" set "FORMANYTHING_HOST=127.0.0.1"
if "%FORMANYTHING_PORT%"=="" set "FORMANYTHING_PORT=8660"
if "%FORMANYTHING_RELOAD%"=="0" (
  venv\Scripts\python.exe -m uvicorn app.main:app --host %FORMANYTHING_HOST% --port %FORMANYTHING_PORT%
) else (
  venv\Scripts\python.exe -m uvicorn app.main:app --reload --reload-dir app --host %FORMANYTHING_HOST% --port %FORMANYTHING_PORT%
)
