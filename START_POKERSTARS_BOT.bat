@echo off
chcp 65001 >nul
title PokerStars Bot - Automatinis Žaidimas

REM Nustatome klaidas
setlocal enabledelayedexpansion

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        🎰 POKERSTARS BOT - AUTOMATINIS ŽAIDIMAS             ║
echo ║                                                              ║
echo ║        🤖 AI + ML mokymasis iš jūsų rankų                   ║
echo ║        🎯 Multi-table palaikymas (1-20 stalų)               ║
echo ║        🧠 Automatinis tobulėjimas                           ║
echo ║        📊 Išsamus logging ir error handling                 ║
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

REM Rodykite bot meniu
:menu
cls
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        🤖 POKERSTARS BOT MENIU                              ║
echo ║                                                              ║
echo ║    1. 🚀 Paleisti botą (su duomenimis)                     ║
echo ║    2. 🔧 Įdiegti priklausomybes                            ║
echo ║    3. 🧠 Patikrinti mokymosi būseną                        ║
echo ║    4. 📊 Peržiūrėti log failus                             ║
echo ║    5. ❓ Pagalba ir instrukcijos                            ║
echo ║    6. ❌ Išeiti                                             ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

set /p choice="Pasirinkite (1-6): "

if "%choice%"=="1" goto start_bot
if "%choice%"=="2" goto install
if "%choice%"=="3" goto check_learning
if "%choice%"=="4" goto view_logs
if "%choice%"=="5" goto help
if "%choice%"=="6" goto exit
goto menu

:start_bot
echo.
echo 🎰 POKERSTARS BOT PALEIDIMAS
echo.
echo ⚠️  REIKALINGI DUOMENYS:
echo    - PokerStars vartotojo vardas
echo    - PokerStars slaptažodis
echo    - Maksimalus stalų skaičius (1-20)
echo.
echo ⚠️  SVARBU:
echo    - Įsitikinkite, kad PokerStars klientas atidarytas
echo    - Botas prisijungs prie jūsų paskyros
echo    - Visi veiksmai bus įrašyti į log failus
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
echo 🔧 Ar norite įjungti debug režimą? (y/n, default n)
set /p debug_choice="Debug režimas: "
if /i "%debug_choice%"=="y" (
    set debug_flag=-Debug
) else (
    set debug_flag=
)

echo.
echo 🚀 Paleidžiame PokerStars botą...
echo.
echo ⚠️  Botas pradės veikti. Norėdami sustabdyti, paspauskite Ctrl+C
echo.

powershell -ExecutionPolicy Bypass -File "run_pokerstars.ps1" -Username "%username%" -Password "%password%" -MaxTables %tables% %debug_flag%

echo.
echo 🤖 Botas sustabdytas!
pause
goto menu

:install
echo.
echo 🔧 Įdiegiame priklausomybes...
echo.
echo 📦 Įdiegiame Python paketus...
python -m pip install --upgrade pip
python -m pip install -r requirements_advanced.txt
python -m pip install playwright beautifulsoup4 requests pyautogui pywin32
python -m playwright install chromium
echo.
echo ✅ Priklausomybės įdiegtos!
pause
goto menu

:check_learning
echo.
echo 🧠 Tikriname mokymosi būseną...
powershell -ExecutionPolicy Bypass -File "run_pokerstars.ps1" -CheckLearning
pause
goto menu

:view_logs
echo.
echo 📊 Peržiūrime log failus...
echo.
if exist "logs" (
    echo 📁 Log failai:
    dir /b logs\*.log
    echo.
    set /p logfile="Įveskite log failo pavadinimą (arba Enter peržiūrėti paskutinį): "
    if "%logfile%"=="" (
        for /f "delims=" %%i in ('dir /b /o-d logs\*.log 2^>nul') do (
            set logfile=%%i
            goto :show_log
        )
        echo ❌ Log failų nerasta!
        pause
        goto menu
    )
    :show_log
    if exist "logs\%logfile%" (
        type "logs\%logfile%"
    ) else (
        echo ❌ Failas nerastas: logs\%logfile%
    )
) else (
    echo ❌ Log katalogo nerasta!
)
echo.
pause
goto menu

:help
cls
echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        ❓ POKERSTARS BOT PAGALBA                             ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
echo 🤖 KAS YRA POKERSTARS BOT:
echo   - Automatiškai žaidžia PokerStars
echo   - AI mokosi iš jūsų žaidimo
echo   - Palaiko 1-20 stalų vienu metu
echo   - Išsamus logging ir error handling
echo.
echo 🔧 REIKALAVIMAI:
echo   - Windows 10/11
echo   - Python 3.8+
echo   - PokerStars klientas
echo   - Interneto ryšys
echo   - PokerStars paskyra
echo.
echo ⚠️  SVARBU:
echo   - Botas prisijungs prie jūsų paskyros
echo   - Naudokite atsargiai
echo   - Visi veiksmai įrašomi į log failus
echo   - Galite sustabdyti su Ctrl+C
echo.
echo 📊 LOG FAILAI:
echo   - Visi logai saugomi logs/ kataloge
echo   - Kiekvienas paleidimas turi savo log failą
echo   - Galite peržiūrėti su opcija 4
echo.
echo 🆘 PROBLEMOS:
echo   - Patikrinkite log failus
echo   - Įdiekite priklausomybes su opcija 2
echo   - Paleiskite kaip administratorius
echo   - Patikrinkite PokerStars prisijungimą
echo.
pause
goto menu

:exit
echo.
echo 👋 Ačiū už naudojimąsi PokerStars Bot!
echo.
echo 🌟 Sėkmingų žaidimų!
echo.
pause
exit /b 0
