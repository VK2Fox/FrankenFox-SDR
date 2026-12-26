@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -File "%~dp0FrankenFox-Manager.ps1"
pause
