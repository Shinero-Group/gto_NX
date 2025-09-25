@echo off
chcp 65001 >nul
title Boss Agent - Sistemos Testas

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        🔧 BOSS AGENT - SISTEMOS TESTAS                      ║
echo ║                                                              ║
echo ║        Tikriname ar viskas veikia teisingai                 ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

echo 🔍 Tikriname Python...
python --version
if errorlevel 1 (
    echo ❌ Python nerastas!
    goto end
) else (
    echo ✅ Python rastas!
)

echo.
echo 🔍 Tikriname failus...
if exist "START_BOSS_AGENT.bat" (
    echo ✅ START_BOSS_AGENT.bat - OK
) else (
    echo ❌ START_BOSS_AGENT.bat - NERASTAS
)

if exist "START_TRAINING.bat" (
    echo ✅ START_TRAINING.bat - OK
) else (
    echo ❌ START_TRAINING.bat - NERASTAS
)

if exist "START_POKERSTARS_BOT.bat" (
    echo ✅ START_POKERSTARS_BOT.bat - OK
) else (
    echo ❌ START_POKERSTARS_BOT.bat - NERASTAS
)

if exist "simple_spin_go_trainer.py" (
    echo ✅ simple_spin_go_trainer.py - OK
) else (
    echo ❌ simple_spin_go_trainer.py - NERASTAS
)

if exist "run_training.ps1" (
    echo ✅ run_training.ps1 - OK
) else (
    echo ❌ run_training.ps1 - NERASTAS
)

if exist "run_pokerstars.ps1" (
    echo ✅ run_pokerstars.ps1 - OK
) else (
    echo ❌ run_pokerstars.ps1 - NERASTAS
)

echo.
echo 🔍 Tikriname Python modulius...
python -c "import sqlite3; print('✅ sqlite3 - OK')" 2>nul || echo "❌ sqlite3 - NERASTAS"
python -c "import json; print('✅ json - OK')" 2>nul || echo "❌ json - NERASTAS"
python -c "import random; print('✅ random - OK')" 2>nul || echo "❌ random - NERASTAS"
python -c "import time; print('✅ time - OK')" 2>nul || echo "❌ time - NERASTAS"

echo.
echo 🔍 Tikriname katalogus...
if not exist "data" (
    echo 📁 Kuriam data katalogą...
    mkdir data
    echo ✅ data katalogas sukurtas
) else (
    echo ✅ data katalogas - OK
)

if not exist "logs" (
    echo 📁 Kuriam logs katalogą...
    mkdir logs
    echo ✅ logs katalogas sukurtas
) else (
    echo ✅ logs katalogas - OK
)

if not exist "templates" (
    echo 📁 Kuriam templates katalogą...
    mkdir templates
    echo ✅ templates katalogas sukurtas
) else (
    echo ✅ templates katalogas - OK
)

echo.
echo 🧪 Testuojame treniruotės sistemą...
python simple_spin_go_trainer.py --statistics
if errorlevel 1 (
    echo ❌ Treniruotės sistema neveikia
) else (
    echo ✅ Treniruotės sistema veikia
)

echo.
echo 🧪 Testuojame PowerShell skriptus...
powershell -ExecutionPolicy Bypass -Command "Get-ExecutionPolicy" >nul 2>&1
if errorlevel 1 (
    echo ❌ PowerShell neveikia
) else (
    echo ✅ PowerShell veikia
)

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║        🎉 SISTEMOS TESTAS BAIGTAS                           ║
echo ║                                                              ║
echo ║        Dabar galite naudoti:                                ║
echo ║        - START_BOSS_AGENT.bat (pagrindinis meniu)           ║
echo ║        - START_TRAINING.bat (treniruotės)                   ║
echo ║        - START_POKERSTARS_BOT.bat (bot)                     ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

:end
echo.
echo ✅ Testas baigtas! Galite naudoti batch failus.
timeout /t 3 /nobreak >nul
