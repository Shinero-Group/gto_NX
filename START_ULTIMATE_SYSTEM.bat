@echo off
chcp 65001 >nul
title Ultimate Poker System

:MAIN_MENU
cls
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        🚀 ULTIMATE POKER SYSTEM                             ║
echo ║                                                              ║
echo ║        3 Botai + AI Mokymasis + Strategijos                 ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
echo Pasirinkite režimą:
echo.
echo 1. 🎮 Treniruotės režimas (3 botai žaidžia vienas prieš kitą)
echo 2. 🏆 Turnyrų režimas (SNG turnyrai)
echo 3. 🎲 Mišrus režimas (atsitiktinai pasirenka)
echo 4. 📊 Peržiūrėti statistikas
echo 5. 🔧 Įdiegti priklausomybes
echo 6. ❌ Išeiti
echo.
set /p choice="Įveskite pasirinkimą (1-6): "

if "%choice%"=="1" goto TRAINING_MODE
if "%choice%"=="2" goto TOURNAMENT_MODE
if "%choice%"=="3" goto MIXED_MODE
if "%choice%"=="4" goto SHOW_STATISTICS
if "%choice%"=="5" goto INSTALL_DEPENDENCIES
if "%choice%"=="6" goto EXIT
goto MAIN_MENU

:TRAINING_MODE
cls
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        🎮 TRENIRUOTĖS REŽIMAS                               ║
echo ║                                                              ║
echo ║        3 botai žaidžia vienas prieš kitą ir mokosi          ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
echo Pasirinkite trukmę:
echo.
echo 1. 🚀 Greita (30 minučių)
echo 2. 📈 Normalus (60 minučių)
echo 3. 🔥 Intensyvus (120 minučių)
echo 4. 🎯 Pasirinkti laiką
echo 5. ⬅️ Grįžti
echo.
set /p duration_choice="Įveskite pasirinkimą (1-5): "

if "%duration_choice%"=="1" (
    set duration=30
    goto START_TRAINING
)
if "%duration_choice%"=="2" (
    set duration=60
    goto START_TRAINING
)
if "%duration_choice%"=="3" (
    set duration=120
    goto START_TRAINING
)
if "%duration_choice%"=="4" goto CUSTOM_DURATION
if "%duration_choice%"=="5" goto MAIN_MENU
goto TRAINING_MODE

:CUSTOM_DURATION
echo.
set /p duration="Įveskite trukmę minutėmis (1-480): "
if %duration% LSS 1 set duration=1
if %duration% GTR 480 set duration=480
goto START_TRAINING

:START_TRAINING
echo.
echo 🚀 Paleidžiame treniruotės režimą...
echo Trukmė: %duration% minučių
echo.
powershell -ExecutionPolicy Bypass -File "run_ultimate_system.ps1" -Mode training -Duration %duration%
echo.
echo ✅ Treniruotės režimas baigtas!
pause
goto MAIN_MENU

:TOURNAMENT_MODE
cls
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        🏆 TURNYRŲ REŽIMAS                                   ║
echo ║                                                              ║
echo ║        SNG turnyrai su 3 botais                             ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
echo Pasirinkite trukmę:
echo.
echo 1. 🚀 Greita (30 minučių)
echo 2. 📈 Normalus (60 minučių)
echo 3. 🔥 Intensyvus (120 minučių)
echo 4. 🎯 Pasirinkti laiką
echo 5. ⬅️ Grįžti
echo.
set /p duration_choice="Įveskite pasirinkimą (1-5): "

if "%duration_choice%"=="1" (
    set duration=30
    goto START_TOURNAMENT
)
if "%duration_choice%"=="2" (
    set duration=60
    goto START_TOURNAMENT
)
if "%duration_choice%"=="3" (
    set duration=120
    goto START_TOURNAMENT
)
if "%duration_choice%"=="4" goto CUSTOM_DURATION_TOURNAMENT
if "%duration_choice%"=="5" goto MAIN_MENU
goto TOURNAMENT_MODE

:CUSTOM_DURATION_TOURNAMENT
echo.
set /p duration="Įveskite trukmę minutėmis (1-480): "
if %duration% LSS 1 set duration=1
if %duration% GTR 480 set duration=480
goto START_TOURNAMENT

:START_TOURNAMENT
echo.
echo 🏆 Paleidžiame turnyrų režimą...
echo Trukmė: %duration% minučių
echo.
powershell -ExecutionPolicy Bypass -File "run_ultimate_system.ps1" -Mode tournament -Duration %duration%
echo.
echo ✅ Turnyrų režimas baigtas!
pause
goto MAIN_MENU

:MIXED_MODE
cls
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        🎲 MIŠRUS REŽIMAS                                    ║
echo ║                                                              ║
echo ║        Atsitiktinai pasirenka treniruotę ar turnyrą         ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
echo Pasirinkite trukmę:
echo.
echo 1. 🚀 Greita (30 minučių)
echo 2. 📈 Normalus (60 minučių)
echo 3. 🔥 Intensyvus (120 minučių)
echo 4. 🎯 Pasirinkti laiką
echo 5. ⬅️ Grįžti
echo.
set /p duration_choice="Įveskite pasirinkimą (1-5): "

if "%duration_choice%"=="1" (
    set duration=30
    goto START_MIXED
)
if "%duration_choice%"=="2" (
    set duration=60
    goto START_MIXED
)
if "%duration_choice%"=="3" (
    set duration=120
    goto START_MIXED
)
if "%duration_choice%"=="4" goto CUSTOM_DURATION_MIXED
if "%duration_choice%"=="5" goto MAIN_MENU
goto MIXED_MODE

:CUSTOM_DURATION_MIXED
echo.
set /p duration="Įveskite trukmę minutėmis (1-480): "
if %duration% LSS 1 set duration=1
if %duration% GTR 480 set duration=480
goto START_MIXED

:START_MIXED
echo.
echo 🎲 Paleidžiame mišrų režimą...
echo Trukmė: %duration% minučių
echo.
powershell -ExecutionPolicy Bypass -File "run_ultimate_system.ps1" -Mode mixed -Duration %duration%
echo.
echo ✅ Mišrus režimas baigtas!
pause
goto MAIN_MENU

:SHOW_STATISTICS
cls
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        📊 SISTEMOS STATISTIKOS                              ║
echo ║                                                              ║
echo ║        Peržiūrime Ultimate Poker System statistikas         ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
powershell -ExecutionPolicy Bypass -File "run_ultimate_system.ps1" -Statistics
echo.
pause
goto MAIN_MENU

:INSTALL_DEPENDENCIES
cls
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        🔧 PRIKLAUSOMYBIŲ ĮDIEGIMAS                          ║
echo ║                                                              ║
echo ║        Įdiegiame Python priklausomybes                      ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
echo Įdiegiame Python priklausomybes...
echo.

echo 📦 Įdiegiame numpy...
python -m pip install numpy
echo.

echo 📦 Įdiegiame sqlite3...
python -m pip install sqlite3
echo.

echo 📦 Įdiegiame kitas priklausomybes...
python -m pip install -r requirements.txt
echo.

echo ✅ Priklausomybės įdiegtos!
echo.
pause
goto MAIN_MENU

:EXIT
echo.
echo 👋 Ačiū už naudojimąsi Ultimate Poker System!
echo.
timeout /t 3 /nobreak >nul
exit

:ERROR
echo.
echo ❌ Klaida! Bandykite dar kartą.
echo.
pause
goto MAIN_MENU
