@echo off
setlocal
rem Start the local static server for PRISM holo pack (zero dependencies).
rem Uses the Node.js bundled with DeepSeek Harness, else node from PATH.
set "NODE_EXE=%USERPROFILE%\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe"
if exist "%NODE_EXE%" goto run
where node >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Node.js not found. Install Node.js 18+ and retry.
  pause
  exit /b 1
)
set "NODE_EXE=node"
:run
cd /d "%~dp0"
"%NODE_EXE%" server.mjs
pause
