@echo off
cd /d "%~dp0"
node serve-and-check.cjs --serve
pause
