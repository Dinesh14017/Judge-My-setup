@echo off
title Frontend - Judge My Setup
echo ====================================
echo Starting Next.js Frontend Server...
echo ====================================
cd /d "%~dp0frontend"
echo.
echo Running npm run dev on http://localhost:3000 ...
echo.
npm run dev
pause
