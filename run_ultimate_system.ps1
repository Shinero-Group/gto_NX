#Requires -Version 5.0

<#
.SYNOPSIS
    Ultimate Poker System - PowerShell Wrapper
    
.DESCRIPTION
    Paleidžia Ultimate Poker System su 3 botais, AI mokymasi ir pažangiomis strategijomis
    
.PARAMETER Mode
    Sistemos režimas: training, tournament, mixed
    
.PARAMETER Duration
    Trukmė minutėmis (numatytasis: 60)
    
.PARAMETER Statistics
    Rodo sistemos statistikas
    
.PARAMETER Help
    Rodo pagalbą
#>

param(
    [Parameter(Mandatory=$false, HelpMessage="Sistemos režimas: training, tournament, mixed")]
    [ValidateSet("training", "tournament", "mixed")]
    [string]$Mode = "training",
    
    [Parameter(Mandatory=$false, HelpMessage="Trukmė minutėmis")]
    [ValidateRange(1, 480)]
    [int]$Duration = 60,
    
    [Parameter(Mandatory=$false, HelpMessage="Rodo statistikas")]
    [switch]$Statistics,
    
    [Parameter(Mandatory=$false, HelpMessage="Rodo pagalbą")]
    [switch]$Help
)

# Funkcijos
function Write-Log {
    param([string]$Message, [string]$Level = "INFO")
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "[$timestamp] [$Level] $Message"
    Write-Host $logMessage
}

function Show-Header {
    Write-Host ""
    Write-Host "╔══════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
    Write-Host "║                                                              ║" -ForegroundColor Cyan
    Write-Host "║        🚀 ULTIMATE POKER SYSTEM                             ║" -ForegroundColor Cyan
    Write-Host "║                                                              ║" -ForegroundColor Cyan
    Write-Host "║        3 Botai + AI Mokymasis + Strategijos                 ║" -ForegroundColor Cyan
    Write-Host "║                                                              ║" -ForegroundColor Cyan
    Write-Host "╚══════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
    Write-Host ""
}

function Test-Requirements {
    Write-Log "Tikriname reikalavimus..."
    
    # Tikrina Python
    try {
        $pythonVersion = python --version 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Log "✅ Python rastas: $pythonVersion" "SUCCESS"
        } else {
            Write-Log "❌ Python nerastas!" "ERROR"
            return $false
        }
    } catch {
        Write-Log "❌ Python nerastas!" "ERROR"
        return $false
    }
    
    # Tikrina failus
    $requiredFiles = @(
        "ultimate_poker_system.py",
        "advanced_multi_bot_system.py",
        "ai_learning_system.py",
        "advanced_strategy_system.py",
        "tournament_system.py"
    )
    
    foreach ($file in $requiredFiles) {
        if (Test-Path $file) {
            Write-Log "✅ $file - OK" "SUCCESS"
        } else {
            Write-Log "❌ $file - NERASTAS!" "ERROR"
            return $false
        }
    }
    
    # Tikrina katalogus
    $requiredDirs = @("data", "models", "logs")
    foreach ($dir in $requiredDirs) {
        if (Test-Path $dir) {
            Write-Log "✅ $dir katalogas - OK" "SUCCESS"
        } else {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
            Write-Log "✅ $dir katalogas sukurtas" "SUCCESS"
        }
    }
    
    return $true
}

function Start-UltimateSystem {
    param([string]$Mode, [int]$Duration)
    
    Write-Log "Paleidžiame Ultimate Poker System..."
    Write-Log "Režimas: $Mode"
    Write-Log "Trukmė: $Duration minučių"
    
    try {
        # Paleidžia Python skriptą
        $pythonArgs = @(
            "ultimate_poker_system.py",
            "--mode", $Mode,
            "--duration", $Duration
        )
        
        Write-Log "Vykdome: python $($pythonArgs -join ' ')"
        
        $process = Start-Process -FilePath "python" -ArgumentList $pythonArgs -NoNewWindow -PassThru -Wait
        
        if ($process.ExitCode -eq 0) {
            Write-Log "✅ Ultimate Poker System baigtas sėkmingai!" "SUCCESS"
        } else {
            Write-Log "❌ Ultimate Poker System baigtas su klaida (kodas: $($process.ExitCode))" "ERROR"
        }
        
    } catch {
        Write-Log "❌ Klaida paleidžiant sistemą: $($_.Exception.Message)" "ERROR"
    }
}

function Show-Statistics {
    Write-Log "Gauname sistemos statistikas..."
    
    try {
        $output = & python ultimate_poker_system.py --statistics 2>&1
        Write-Host $output
        
        Write-Log "✅ Statistikos parodytos sėkmingai" "SUCCESS"
    } catch {
        Write-Log "❌ Klaida gaunant statistikas: $($_.Exception.Message)" "ERROR"
    }
}

function Show-Help {
    Write-Host ""
    Write-Host "ULTIMATE POKER SYSTEM - PAGALBA" -ForegroundColor Yellow
    Write-Host "=" * 50 -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Naudojimas:"
    Write-Host "  .\run_ultimate_system.ps1 -Mode training -Duration 60"
    Write-Host "  .\run_ultimate_system.ps1 -Mode tournament -Duration 30"
    Write-Host "  .\run_ultimate_system.ps1 -Mode mixed -Duration 120"
    Write-Host "  .\run_ultimate_system.ps1 -Statistics"
    Write-Host ""
    Write-Host "Parametrai:"
    Write-Host "  -Mode        Režimas: training, tournament, mixed"
    Write-Host "  -Duration    Trukmė minutėmis (1-480)"
    Write-Host "  -Statistics  Rodo statistikas"
    Write-Host "  -Help        Rodo šią pagalbą"
    Write-Host ""
    Write-Host "Režimai:"
    Write-Host "  training     - Treniruotės režimas (3 botai žaidžia vienas prieš kitą)"
    Write-Host "  tournament   - Turnyrų režimas (SNG turnyrai)"
    Write-Host "  mixed        - Mišrus režimas (atsitiktinai pasirenka)"
    Write-Host ""
    Write-Host "Funkcijos:"
    Write-Host "  🤖 3 pažangūs botai (Aggressive, Conservative, Adaptive)"
    Write-Host "  🧠 AI mokymasis be klaidų"
    Write-Host "  📈 Pažangios strategijos (GTO, Exploitative, Adaptive)"
    Write-Host "  🏆 Turnyrų sistema"
    Write-Host "  📊 Išsamios statistikos"
    Write-Host ""
}

# Pagrindinis kodas
try {
    Show-Header
    
    if ($Help) {
        Show-Help
        exit 0
    }
    
    if ($Statistics) {
        if (Test-Requirements) {
            Show-Statistics
        } else {
            Write-Log "❌ Reikalavimai neatitinka" "ERROR"
            exit 1
        }
        exit 0
    }
    
    # Tikrina reikalavimus
    if (-not (Test-Requirements)) {
        Write-Log "❌ Reikalavimai neatitinka. Paleiskite su -Help parametru." "ERROR"
        exit 1
    }
    
    # Pradeda sistemą
    Start-UltimateSystem -Mode $Mode -Duration $Duration
    
    Write-Log "Ultimate Poker System baigtas!"
    
} catch {
    Write-Log "❌ Kritinė klaida: $($_.Exception.Message)" "ERROR"
    exit 1
} finally {
    Write-Log "Skriptas baigė darbą"
}
