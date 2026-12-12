@echo off
chcp 65001 >nul
title Kaloriju skaititajs
cd /d "%~dp0"

echo ==========================================
echo   Kaloriju skaititajs - palaisana
echo ==========================================

where git >nul 2>nul
if %errorlevel%==0 if exist ".git" (
    echo [1/5] Atjaunina kodu no GitHub...
    git pull --ff-only
)

if not exist ".venv\Scripts\python.exe" (
    echo [2/5] Izveido virtualo vidi...
    python -m venv .venv
    if errorlevel 1 (
        echo [KLUDA] Python nav atrasts. Uzstadiet Python 3.11 vai jaunaku no https://www.python.org/downloads/
        echo Uzstadot atzimejiet "Add python.exe to PATH".
        pause
        exit /b 1
    )
)

echo [3/5] Parbauda atkaribas...
".venv\Scripts\python.exe" -m pip install -q --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
    echo [KLUDA] Neizdevas uzstadit atkaribas. Parbaudiet interneta savienojumu.
    pause
    exit /b 1
)

if not exist ".env" if exist "..\env.txt" (
    echo Atrasts ..\env.txt - tiek izmantots ka .env
    copy /y "..\env.txt" ".env" >nul
)
if not exist ".env" (
    echo [KLUDA] Nav atrasts fails .env ar MongoDB pieslegumu.
    echo Nokopejiet .env.example ar nosaukumu .env un ierakstiet savu MONGODB_URI.
    echo Tiessaistes versija bez instalesanas: skatiet README.md
    pause
    exit /b 1
)

echo [4/5] Sagatavo datubazi...
".venv\Scripts\python.exe" manage.py migrate --noinput
".venv\Scripts\python.exe" manage.py sagatavot
if errorlevel 1 (
    echo [KLUDA] Neizdevas pieslegties MongoDB. Parbaudiet MONGODB_URI faila .env
    pause
    exit /b 1
)

echo [5/5] Palaiz serveri: http://127.0.0.1:8000/
echo Lai apturetu serveri, aizveriet so logu vai nospiediet Ctrl+C.
start "" cmd /c "timeout /t 4 >nul & start http://127.0.0.1:8000/"
".venv\Scripts\python.exe" manage.py runserver
pause
