@echo off
chcp 65001 >nul
title DDI Frontend
color 0B

echo.
echo ============================================
echo   DDI Prediction - Frontend React
echo ============================================
echo.

cd /d "%~dp0frontend"

if not exist node_modules (
    echo Installation des packages npm...
    call npm install
    echo.
)

echo ============================================
echo   FRONTEND DEMARRE !
echo   Ouvre : http://localhost:3000
echo ============================================
echo.

call npm run dev

pause
