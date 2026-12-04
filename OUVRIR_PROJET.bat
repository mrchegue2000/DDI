@echo off
setlocal
chcp 65001 >nul
title DDI Prediction - Demarrage
color 0A

set "ROOT=%~dp0"
set "BACKEND=%ROOT%backend"
set "FRONTEND=%ROOT%frontend"
set "VENV_PY=%BACKEND%\venv\Scripts\python.exe"

echo.
echo ============================================================
echo    DDI Prediction - Demarrage de l'application
echo ============================================================
echo.

if not exist "%VENV_PY%" (
    echo [ERREUR] Environnement Python introuvable.
    echo Lancez INSTALLER.bat une premiere fois.
    pause
    exit /b 1
)

where npm.cmd >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Node.js / npm introuvable dans PATH.
    echo Installez Node.js puis relancez ce fichier.
    pause
    exit /b 1
)

if not exist "%FRONTEND%\node_modules" (
    echo Installation des dependances du frontend...
    pushd "%FRONTEND%"
    call npm.cmd install
    if errorlevel 1 (
        popd
        echo [ERREUR] L'installation npm a echoue.
        pause
        exit /b 1
    )
    popd
)

echo Verification du backend sur http://localhost:8001/health...
"%VENV_PY%" -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8001/health', timeout=1)" >nul 2>&1
if errorlevel 1 (
    echo Demarrage du backend...
    start "DDI Backend" /D "%BACKEND%" "%VENV_PY%" app_simple.py 8001
) else (
    echo Backend deja actif.
)

echo Verification du frontend sur http://localhost:5173...
"%VENV_PY%" -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5173', timeout=1)" >nul 2>&1
if errorlevel 1 (
    echo Demarrage du frontend...
    start "DDI Frontend" /D "%FRONTEND%" cmd.exe /k "npm.cmd run dev"
) else (
    echo Frontend deja actif.
)

echo.
echo Attente du demarrage des services...
set /a tries=0

:wait_backend
set /a tries+=1
"%VENV_PY%" -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8001/health', timeout=1)" >nul 2>&1
if not errorlevel 1 goto backend_ready
if %tries% geq 60 goto startup_error
"%VENV_PY%" -c "import time; time.sleep(1)"
goto wait_backend

:backend_ready
echo [OK] Backend pret.
set /a tries=0

:wait_frontend
set /a tries+=1
"%VENV_PY%" -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5173', timeout=1)" >nul 2>&1
if not errorlevel 1 goto frontend_ready
if %tries% geq 60 goto startup_error
"%VENV_PY%" -c "import time; time.sleep(1)"
goto wait_frontend

:frontend_ready
echo [OK] Frontend pret.
echo.
echo ============================================================
echo    Application disponible : http://localhost:5173
echo    API : http://localhost:8001/docs
echo ============================================================
start "" "http://localhost:5173"
exit /b 0

:startup_error
echo.
echo [ERREUR] Un service n'a pas repondu dans le delai imparti.
echo Verifiez les fenetres Backend et Frontend ainsi que les ports 8001 et 5173.
echo Aucun processus n'a ete arrete automatiquement.
pause
exit /b 1