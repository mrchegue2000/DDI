@echo off
chcp 65001 >nul
title DDI Prediction - Installation
color 0E

set ROOT=%~dp0
set BACKEND=%ROOT%backend
set FRONTEND=%ROOT%frontend

echo.
echo ============================================================
echo    DDI Prediction  -  Installation (premiere fois)
echo    Duree estimee : 3-8 minutes
echo ============================================================
echo.

:: ── Python 3.12 ──────────────────────────────────────────────
echo [1/4] Verification de Python 3.12...
py -3.12 --version >nul 2>&1
if errorlevel 1 (
    echo  ERREUR: Python 3.12 introuvable.
    echo  Installe-le depuis : https://www.python.org/downloads/release/python-3121/
    echo  Coche "Add to PATH" pendant l'installation.
    pause
    exit /b 1
)
echo  OK - Python 3.12 trouve.

:: ── Venv ──────────────────────────────────────────────────────
echo.
echo [2/4] Creation de l'environnement Python...
if exist "%BACKEND%\venv" (
    echo  Venv deja present, mise a jour...
) else (
    py -3.12 -m venv "%BACKEND%\venv"
    echo  Venv cree.
)

:: ── Packages Python ───────────────────────────────────────────
echo.
echo [3/4] Installation des packages Python...
"%BACKEND%\venv\Scripts\python.exe" -m pip install --upgrade pip --quiet
"%BACKEND%\venv\Scripts\python.exe" -m pip install --prefer-binary ^
    "numpy>=2.0.0" "scipy>=1.13.0" "scikit-learn>=1.5.0" ^
    "pandas>=2.2.0" "matplotlib>=3.9.0" "Pillow>=10.3.0" ^
    "fastapi>=0.111.0" "uvicorn[standard]>=0.29.0" ^
    "pydantic>=2.7.1" "pydantic-settings>=2.2.1" ^
    "rdflib>=7.0.0" "owlrl>=6.0.2" "pyshacl>=0.25.0" ^
    "SPARQLWrapper>=2.0.0" "networkx>=3.3" ^
    "httpx>=0.27.0" "requests>=2.31.0" ^
    "python-multipart>=0.0.9" "python-dotenv>=1.0.1" ^
    "loguru>=0.7.2" "tqdm>=4.66.4" ^
    "sqlalchemy[asyncio]>=2.0.0" "aiosqlite>=0.20.0" ^
    "passlib" "bcrypt" ^
    --quiet
echo  Packages Python installes.

:: ── Packages npm ──────────────────────────────────────────────
echo.
echo [4/4] Installation des packages npm (frontend)...
where npm >nul 2>&1
if errorlevel 1 (
    echo  ERREUR: Node.js / npm non trouve.
    echo  Installe-le depuis : https://nodejs.org/
    pause
    exit /b 1
)
pushd "%FRONTEND%"
call npm install
popd
echo  Packages npm installes.

echo.
echo ============================================================
echo    Installation terminee !
echo.
echo    Lance maintenant : OUVRIR_PROJET.bat
echo    (ou double-clique sur le raccourci bureau)
echo ============================================================
echo.
pause
