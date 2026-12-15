@echo off
setlocal
set "WORKSPACE=%USERPROFILE%\Documents\CreativeProduction\Production\WorldComposer"
cd /d "%~dp0"
echo Open http://127.0.0.1:8770/ in your browser.
echo Press Ctrl+C to stop.
node server.mjs 8770 "%WORKSPACE%"
