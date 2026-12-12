@echo off
chcp 65001 >nul
title Produktu imports no Open Food Facts
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [KLUDA] Vispirms vienreiz palaidiet app_launch.bat
    pause
    exit /b 1
)
if not exist ".env" (
    echo [KLUDA] Nav atrasts fails .env ar MongoDB pieslegumu.
    pause
    exit /b 1
)

echo Parbauda atkaribas...
".venv\Scripts\python.exe" -m pip install -q --disable-pip-version-check -r requirements.txt
".venv\Scripts\python.exe" manage.py sagatavot

echo.
echo Lejupielade Open Food Facts datu eksportu (~7 GB) un atlasa Latvija pardotos produktus ar latviskiem nosaukumiem.
echo Tas aiznem ~10-30 minutes atkariba no interneta atruma. Neaizveriet logu.
echo.
".venv\Scripts\python.exe" manage.py importet_produktus --valsts latvia
pause
