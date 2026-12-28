@echo off
title Diagnostic - Judge My Setup
cd /d "%~dp0"
echo Running diagnostics... please wait about 15 seconds.
"%~dp0venv\Scripts\python.exe" "%~dp0diagnose.py"
pause
