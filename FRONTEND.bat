@echo off
setlocal
chcp 65001 >nul
title DDI Prediction - Frontend
color 0B

echo ============================================
echo   DDI Frontend - Lancement local
echo ============================================
echo.

set "FRONTEND=%~dp0frontend"
where npm.cmd >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Node.js / npm introuvable dans PATH.
    pause
    exit /b 1
)

if not exist "%FRONTEND%\node_modules" (
    echo Installation initiale des packages npm...
    pushd "%FRONTEND%"
    call npm.cmd install
    if errorlevel 1 (
        popd
        echo ERREUR: installation npm echouee.
        pause
        exit /b 1
    )
    popd
)

echo Demarrage du frontend sur http://localhost:5173
echo Le backend doit etre lance avec OUVRIR_PROJET.bat.
echo.
pushd "%FRONTEND%"
call npm.cmd run dev
set "EXIT_CODE=%ERRORLEVEL%"
popd

pause
exit /b %EXIT_CODE%
