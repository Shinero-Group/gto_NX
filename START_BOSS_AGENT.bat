@echo off
chcp 65001 >nul
title Boss Agent - PokerStars Bot & Training System

REM Nustatome klaidas
setlocal enabledelayedexpansion

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        🌟 BOSS AGENT - POKERSTARS BOT & TRAINING             ║
echo ║                                                              ║
echo ║        🎰 PokerStars Bot - Automatinis žaidimas             ║
echo ║        🎮 Spin & Go Treniruotės - Mokymasis                 ║
echo ║        📊 Statistikos ir analizė                            ║
echo ║        🤖 AI + ML mokymasis                                 ║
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

REM Rodykite meniu
:menu
cls
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        🌟 BOSS AGENT - PAGALBINIS MENIU                     ║
echo ║                                                              ║
echo ║    1. 🎰 PokerStars Bot - Automatinis žaidimas             ║
echo ║    2. 🎮 Spin & Go Treniruotės - Mokymasis                 ║
echo ║    3. 🚀 Ultimate Poker System (3 Botai + AI)              ║
echo ║    4. 📊 Peržiūrėti statistikas                            ║
echo ║    5. 🔧 Įdiegti priklausomybes                            ║
echo ║    6. ❓ Pagalba ir instrukcijos                            ║
echo ║    7. ❌ Išeiti                                             ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

set /p choice="Pasirinkite (1-7): "

if "%choice%"=="1" goto pokerstars
if "%choice%"=="2" goto training
if "%choice%"=="3" goto ultimate
if "%choice%"=="4" goto statistics
if "%choice%"=="5" goto install
if "%choice%"=="6" goto help
if "%choice%"=="7" goto exit
goto menu

:pokerstars
echo.
echo 🎰 Paleidžiame PokerStars Bot...
echo.
echo ⚠️  REIKALINGI DUOMENYS:
echo    - PokerStars vartotojo vardas
echo    - PokerStars slaptažodis
echo    - Maksimalus stalų skaičius (1-20)
echo.
set /p username="👤 Įveskite PokerStars vardą: "
if "%username%"=="" (
    echo ❌ Vardas negali būti tuščias!
    pause
    goto menu
)

set /p password="🔒 Įveskite slaptažodį: "
if "%password%"=="" (
    echo ❌ Slaptažodis negali būti tuščias!
    pause
    goto menu
)

set /p tables="🎯 Maksimalus stalų skaičius (1-20, default 6): "
if "%tables%"=="" set tables=6

echo.
echo 🚀 Paleidžiame botą...
powershell -ExecutionPolicy Bypass -File "run_pokerstars.ps1" -Username "%username%" -Password "%password%" -MaxTables %tables%
goto menu

:ultimate
echo.
echo 🚀 Paleidžiame Ultimate Poker System...
echo.
call START_ULTIMATE_SYSTEM.bat
echo.
echo ✅ Ultimate Poker System baigtas!
pause
goto menu

:training
echo.
echo 🎮 Paleidžiame Spin & Go Treniruotę...
echo.
set /p playername="👤 Įveskite savo vardą: "
if "%playername%"=="" set playername=Anonimas

echo.
echo Pasirinkite treniruotės režimą:
echo   1. 🚀 Greita (5 žaidimai)
echo   2. 📈 Normalus (10 žaidimų)
echo   3. 🔥 Intensyvus (20 žaidimų)
echo   4. 🎯 Pasirinkti skaičių
echo.
set /p training_choice="Pasirinkite (1-4): "

if "%training_choice%"=="1" (
    set games=5
    set mode=quick
) else if "%training_choice%"=="2" (
    set games=10
    set mode=normal
) else if "%training_choice%"=="3" (
    set games=20
    set mode=intensive
) else if "%training_choice%"=="4" (
    set /p games="🎮 Kiek žaidimų žaisti (1-50): "
    if "%games%"=="" set games=10
    set mode=normal
) else (
    set games=10
    set mode=normal
)

echo.
echo 🚀 Paleidžiame treniruotę...
powershell -ExecutionPolicy Bypass -File "run_training.ps1" -Mode %mode% -PlayerName "%playername%" -Games %games%
goto menu

:statistics
echo.
echo 📊 Peržiūrime statistikas...
echo.
powershell -ExecutionPolicy Bypass -File "run_training.ps1" -Mode statistics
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

:help
cls
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        ❓ PAGALBA IR INSTRUKCIJOS                            ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
echo 🎰 POKERSTARS BOT:
echo   - Automatiškai žaidžia PokerStars
echo   - Reikia vartotojo vardo ir slaptažodžio
echo   - Palaiko 1-20 stalų vienu metu
echo   - AI mokosi iš jūsų žaidimo
echo.
echo 🎮 SPIN & GO TRENIRUOTĖS:
echo   - Simuliuoja tikrus Spin & Go žaidimus
echo   - Mokosi rankų vertės ir strategijos
echo   - Rodo išsamias statistikas
echo   - Tinkamas visiems lygiams
echo.
echo 📊 STATISTIKOS:
echo   - Laimėjimų procentai
echo   - Pelnas per žaidimą
echo   - Geriausi rezultatai
echo   - Pažangos sekimas
echo.
echo 🔧 REIKALAVIMAI:
echo   - Windows 10/11
echo   - Python 3.8+
echo   - Interneto ryšys
echo   - PokerStars klientas (botui)
echo.
echo 📞 PAGALBA:
echo   - Patikrinkite log failus logs/ kataloge
echo   - Įdiekite priklausomybes su opcija 4
echo   - Paleiskite kaip administratorius jei reikia
echo.
pause
goto menu

:exit
echo.
echo 👋 Ačiū už naudojimąsi Boss Agent!
echo.
echo 🌟 Sėkmingų žaidimų!
echo.
pause
exit /b 0
