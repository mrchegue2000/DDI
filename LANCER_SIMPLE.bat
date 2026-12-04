@echo off
chcp 65001 >nul
title DDI Backend - Demarre instantanement
color 0A

echo.
echo ============================================
echo   DDI Prediction - Backend Simple
echo   Demarre en 2 secondes !
echo ============================================
echo.

cd /d "%~dp0backend"

if not exist venv\Scripts\python.exe (
    echo ERREUR: venv non trouve.
    echo Lance d'abord LANCER.bat pour installer les dependances.
    pause
    exit /b 1
)

echo Verification de FastAPI...
venv\Scripts\python.exe -c "import fastapi, uvicorn; print('OK')" 2>nul
if errorlevel 1 (
    echo Installation FastAPI...
    venv\Scripts\python.exe -m pip install fastapi uvicorn --quiet
)

echo.
echo ============================================
echo   BACKEND DEMARRE !
echo.
echo   API    : http://localhost:8001
echo   Docs   : http://localhost:8001/docs
echo.
echo   Ouvre maintenant DEMARRER_FRONTEND.bat
echo   dans un AUTRE terminal, puis va sur :
echo   http://localhost:3000
echo ============================================
echo.

venv\Scripts\python.exe app_simple.py 8001

pause
