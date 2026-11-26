@echo off
setlocal
cd /d "%~dp0..\frontend"
where node >nul 2>nul || ( echo [formanything] error: Node 20.19, or 22.12 or newer, is required 1>&2 & exit /b 1 )
node -e "const [a, b] = process.versions.node.split('.').map(Number); process.exit(a > 22 || (a === 22 && b >= 12) || (a === 20 && b >= 19) ? 0 : 1)" || ( echo [formanything] error: Node 20.19, or 22.12 or newer, is required 1>&2 & exit /b 1 )
if exist package-lock.json ( call npm ci --no-audit --no-fund || exit /b 1 ) else ( call npm install --no-audit --no-fund || exit /b 1 )
echo [formanything] window installed in frontend\node_modules
exit /b 0
