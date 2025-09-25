@echo off
chcp 65001 >nul
title Spin & Go Treniruotės Simulatorius

REM Nustatome klaidas
setlocal enabledelayedexpansion

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        🎰 SPIN & GO TRENIRUOTĖS SIMULIATORIUS               ║
echo ║                                                              ║
echo ║        🎮 Paprastas kaip žaisti tikrą Spin & Go              ║
echo ║        📊 Išsamios statistikos ir rezultatai                ║
echo ║        🏆 Įvertinimai ir pažangos sekimas                   ║
echo ║        👥 Tinkamas visiems žaidėjams                        ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

REM Tikriname ar Python įdiegtas
echo 🔍 Tikriname Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python nerastas!
    echo.
    echo 📥 Reikia įdiegti Python:
    echo    1. Eikite į https://www.python.org/downloads/
    echo    2. Atsisiųskite ir įdiekite Python 3.8+
    echo    3. Įdiekite su "Add Python to PATH" pažymėtu
    echo.
    echo ⏸️  Paspauskite bet kokį mygtuką išeiti...
    pause >nul
    exit /b 1
)

echo ✅ Python rastas!
echo.

REM Rodykite treniruotės meniu
:menu
cls
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        🎮 SPIN & GO TRENIRUOTĖS MENIU                       ║
echo ║                                                              ║
echo ║    1. 🚀 Greita treniruotė (5 žaidimai)                    ║
echo ║    2. 📈 Normalus režimas (10 žaidimų)                     ║
echo ║    3. 🔥 Intensyvus režimas (20 žaidimų)                   ║
echo ║    4. 🎯 Pasirinkti žaidimų skaičių                        ║
echo ║    5. 📊 Peržiūrėti statistikas                            ║
echo ║    6. 🌐 Atidaryti statistikų puslapį                      ║
echo ║    7. 🔧 Įdiegti priklausomybes                            ║
echo ║    8. ❌ Išeiti                                             ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

set /p choice="Pasirinkite (1-8): "

if "%choice%"=="1" goto quick
if "%choice%"=="2" goto normal
if "%choice%"=="3" goto intensive
if "%choice%"=="4" goto custom
if "%choice%"=="5" goto statistics
if "%choice%"=="6" goto web_stats
if "%choice%"=="7" goto install
if "%choice%"=="8" goto exit
goto menu

:quick
set /p playername="👤 Įveskite savo vardą: "
if "%playername%"=="" set playername=Anonimas
echo.
echo 🚀 Paleidžiame greitą treniruotę...
powershell -ExecutionPolicy Bypass -File "run_training.ps1" -Mode quick -PlayerName "%playername%"
goto menu

:normal
set /p playername="👤 Įveskite savo vardą: "
if "%playername%"=="" set playername=Anonimas
echo.
echo 📈 Paleidžiame normalų režimą...
powershell -ExecutionPolicy Bypass -File "run_training.ps1" -Mode normal -PlayerName "%playername%"
goto menu

:intensive
set /p playername="👤 Įveskite savo vardą: "
if "%playername%"=="" set playername=Anonimas
echo.
echo 🔥 Paleidžiame intensyvų režimą...
powershell -ExecutionPolicy Bypass -File "run_training.ps1" -Mode intensive -PlayerName "%playername%"
goto menu

:custom
set /p playername="👤 Įveskite savo vardą: "
if "%playername%"=="" set playername=Anonimas
set /p games="🎮 Kiek žaidimų žaisti (1-50): "
if "%games%"=="" set games=10
echo.
echo 🎯 Paleidžiame pasirinktą treniruotę...
powershell -ExecutionPolicy Bypass -File "run_training.ps1" -Mode normal -PlayerName "%playername%" -Games %games%
goto menu

:statistics
echo.
echo 📊 Peržiūrime statistikas...
powershell -ExecutionPolicy Bypass -File "run_training.ps1" -Mode statistics
goto menu

:web_stats
echo.
echo 🌐 Atidarome statistikų puslapį...
start "" "templates\training_stats.html"
goto menu

:install
echo.
echo 🔧 Įdiegiame priklausomybes...
echo.
echo 📦 Įdiegiame Python paketus...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install playwright beautifulsoup4 requests
python -m playwright install chromium
echo.
echo ✅ Priklausomybės įdiegtos!
pause
goto menu

:exit
echo.
echo 👋 Ačiū už treniruotę!
echo.
echo 🌟 Sėkmingų žaidimų!
echo.
pause
exit /b 0
