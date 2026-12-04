@echo off
chcp 65001 >nul
title DDI Prediction - Installation et Lancement
color 0A

echo ============================================
echo   DDI Prediction - Installation automatique
echo ============================================
echo.

cd /d "%~dp0backend"

echo [1/5] Suppression de l'ancien venv...
if exist venv rmdir /s /q venv

echo [2/5] Creation du venv Python 3.12...
py -3.12 -m venv venv
if not exist venv\Scripts\python.exe (
    echo ERREUR: Python 3.12 introuvable.
    echo Installe Python 3.12 depuis https://www.python.org/downloads/release/python-3121/
    pause
    exit /b 1
)

echo [3/5] Mise a jour de pip...
venv\Scripts\python.exe -m pip install --upgrade pip --quiet

echo [4/5] Installation des dependances (2-5 minutes)...
venv\Scripts\python.exe -m pip install --prefer-binary "numpy>=2.0.0" --quiet
venv\Scripts\python.exe -m pip install --prefer-binary "scipy>=1.13.0" --quiet
venv\Scripts\python.exe -m pip install --prefer-binary "scikit-learn>=1.5.0" --quiet
venv\Scripts\python.exe -m pip install --prefer-binary "pandas>=2.2.0" --quiet
venv\Scripts\python.exe -m pip install --prefer-binary "matplotlib>=3.9.0" --quiet
venv\Scripts\python.exe -m pip install "fastapi>=0.111.0" "uvicorn[standard]>=0.29.0" --quiet
venv\Scripts\python.exe -m pip install "pydantic>=2.7.1" "pydantic-settings>=2.2.1" --quiet
venv\Scripts\python.exe -m pip install "rdflib>=7.0.0" "owlrl>=6.0.2" "pyshacl>=0.25.0" "SPARQLWrapper>=2.0.0" --quiet
venv\Scripts\python.exe -m pip install "networkx>=3.3" "httpx>=0.27.0" "requests>=2.31.0" --quiet
venv\Scripts\python.exe -m pip install "python-multipart>=0.0.9" "python-dotenv>=1.0.1" "loguru>=0.7.2" "tqdm>=4.66.4" "Pillow>=10.3.0" --quiet
venv\Scripts\python.exe -m pip install "torch-geometric>=2.5.3" "ogb>=1.3.6" --quiet

echo [5/5] Demarrage du serveur backend...
echo.
echo ============================================
echo   Serveur demarre !
echo   Ouvre ton navigateur sur :
echo   http://localhost:8000/docs  (API)
echo ============================================
echo.

venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

pause
