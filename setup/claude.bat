@echo off
setlocal
cd /d "%~dp0.."
where claude >nul 2>nul || ( echo [formanything] error: Claude Code is not installed; see https://claude.com/claude-code 1>&2 & exit /b 1 )
set "PYEXE=python"
if exist backend\venv\Scripts\python.exe set "PYEXE=backend\venv\Scripts\python.exe"
set "ALLOWED="
for /f "delims=" %%t in ('""%PYEXE%" setup\agents.py allowed"') do set "ALLOWED=%%t"
set "CLAUDE_PROJECT_DIR=%CD%"
if defined ALLOWED (
  claude --mcp-config "%CD%\.mcp.json" --allowedTools %ALLOWED% %*
) else (
  claude --mcp-config "%CD%\.mcp.json" %*
)
exit /b %ERRORLEVEL%
