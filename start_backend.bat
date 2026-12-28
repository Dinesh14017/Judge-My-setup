@echo off
title Backend - Judge My Setup
echo ====================================
echo Starting FastAPI Backend Server...
echo ====================================
cd /d "%~dp0backend"
call "%~dp0venv\Scripts\activate.bat"
echo.
echo Virtual environment activated.
echo Starting uvicorn on http://localhost:8000 ...
echo.
uvicorn main:app --reload --port 8000
pause
