@echo off
setlocal
rem Process-only policy; run only a reviewed and trusted manager script.
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0FrankenFox-Manager.ps1"
pause
