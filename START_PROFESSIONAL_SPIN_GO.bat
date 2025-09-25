@echo off
title Professional Spin and Go Trainer
color 0A

echo.
echo    ╔══════════════════════════════════════════════════════════════╗
echo    ║                                                              ║
echo    ║        🎰 PROFESSIONAL SPIN AND GO TRAINER - CHIP EV        ║
echo    ║                                                              ║
echo    ║        Tikri Spin and Go filtrai su Chip EV skaičiavimais!  ║
echo    ║                                                              ║
echo    ╚══════════════════════════════════════════════════════════════╝
echo.

echo 🔧 Tikriname Python...
python --version
if %errorlevel% neq 0 (
    echo ❌ Python nerastas! Įdiekite Python 3.8+
    pause
    exit /b 1
)
echo ✅ Python rastas!

echo.
echo 📦 Įdiegiame priklausomybes...
pip install flask flask-socketio --quiet
echo ✅ Priklausomybės paruoštos!

echo.
echo 🎯 PALEIDŽIAME PROFESSIONAL SPIN AND GO TRAINER...
echo.
echo 🌐 Atsidarys: http://localhost:5000
echo 🎰 Expresso Spin and Go
echo 💰 Chip EV tracking
echo 📍 Pozicijos: BTN, CO, MP, SB, BB (tik 5!)
echo 💰 Stack sizes: Ultra Short, Short, Medium, Deep, Very Deep
echo 🎯 ICM Pressure: Low, Medium, High, Extreme
echo 🎰 Multipliers: 2x, 3x, 4x, 6x, 10x, 25x
echo 📊 Chip EV formula: Net Expected Chips / Number of Games
echo 💡 Profitability threshold: 38.5 chips per game
echo.

REM Paleidžiame Professional Spin and Go treniruoklį
python professional_spin_go_trainer.py

echo.
echo 🎉 PROFESSIONAL SPIN AND GO TRAINER BAIGĖ DARBĄ!
echo.
pause
