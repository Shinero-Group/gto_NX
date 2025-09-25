#Requires -Version 5.0
# Spin & Go Treniruotes Simulatorius
# Versija: 1.0 - Paprastas naudojimas

param(
    [Parameter(Mandatory=$false, HelpMessage="Treniruotes rezimas")]
    [ValidateSet("quick", "normal", "intensive", "statistics")]
    [string]$Mode = "normal",
    
    [Parameter(Mandatory=$false, HelpMessage="Zaidejo vardas")]
    [string]$PlayerName,
    
    [Parameter(Mandatory=$false, HelpMessage="Zaidimu skaicius")]
    [ValidateRange(1, 50)]
    [int]$Games = 10,
    
    [switch]$Help
)

# Pridedame error handling
$ErrorActionPreference = "Continue"
$ProgressPreference = "SilentlyContinue"

# Sukuriame log faila
$LogFile = "logs\training_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"
if (-not (Test-Path "logs")) {
    New-Item -ItemType Directory -Path "logs" -Force | Out-Null
}

function Write-Log {
    param([string]$Message, [string]$Level = "INFO")
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $LogEntry = "[$Timestamp] [$Level] $Message"
    Add-Content -Path $LogFile -Value $LogEntry
    
    switch ($Level) {
        "ERROR" { Write-Host $LogEntry -ForegroundColor Red }
        "WARNING" { Write-Host $LogEntry -ForegroundColor Yellow }
        "SUCCESS" { Write-Host $LogEntry -ForegroundColor Green }
        default { Write-Host $LogEntry -ForegroundColor White }
    }
}

function Show-Header {
    Clear-Host
    Write-Log "Paleidziamas Spin & Go Treniruotes Simulatorius" "INFO"
    
    Write-Host ""
    Write-Host "SPIN & GO TRENIRUOTES SIMULIATORIUS" -ForegroundColor Yellow
    Write-Host "Paprastas kaip zaisti tikra Spin & Go" -ForegroundColor Green
    Write-Host "Isamios statistikos ir rezultatai" -ForegroundColor Green
    Write-Host "Tinkamas visiems zaidejams" -ForegroundColor Green
    Write-Host ""
    Write-Host "Log failas: $LogFile" -ForegroundColor Gray
    Write-Host ""
}

function Show-Help {
    Write-Host "SPIN & GO TRENIRUOTES SIMULIATORIUS - NAUDOJIMAS" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "PALEIDIMAS:" -ForegroundColor Green
    Write-Host "  .\run_training.ps1 -Mode normal -PlayerName 'JusuVardas' -Games 10"
    Write-Host ""
    Write-Host "PARAMETRAI:" -ForegroundColor Green
    Write-Host "  -Mode         Treniruotes rezimas (quick/normal/intensive/statistics)"
    Write-Host "  -PlayerName   Jusu vardas (privalomas treniruotems)"
    Write-Host "  -Games        Zaidimu skaicius (1-50, default: 10)"
    Write-Host "  -Help         Rodo si pagalbos teksta"
    Write-Host ""
    Write-Host "REZIMAI:" -ForegroundColor Cyan
    Write-Host "  quick        - Greita treniruote (5 zaidimai)"
    Write-Host "  normal       - Normalus rezimas (10 zaidimu)"
    Write-Host "  intensive    - Intensyvus rezimas (20 zaidimu)"
    Write-Host "  statistics   - Perziureti statistikas"
    Write-Host ""
    Write-Host "PAVYZDZIAI:" -ForegroundColor Magenta
    Write-Host "  .\run_training.ps1 -Mode quick -PlayerName 'Jonas'"
    Write-Host "  .\run_training.ps1 -Mode normal -PlayerName 'Jonas' -Games 15"
    Write-Host "  .\run_training.ps1 -Mode intensive -PlayerName 'Jonas' -Games 30"
    Write-Host "  .\run_training.ps1 -Mode statistics"
    Write-Host "  .\run_training.ps1 -Help"
    Write-Host ""
}

function Test-Requirements {
    Write-Log "Tikriname reikalingas priklausomybes..." "INFO"
    
    $requirements = @(
        @{Name="Python"; Command="python --version"; Required=$true},
        @{Name="SQLite3"; Command="python -c 'import sqlite3'"; Required=$true}
    )
    
    $allGood = $true
    
    foreach ($req in $requirements) {
        try {
            $result = Invoke-Expression $req.Command 2>$null
            if ($LASTEXITCODE -eq 0 -or $result) {
                Write-Log "$($req.Name) - OK" "SUCCESS"
            } else {
                Write-Log "$($req.Name) - NERASTAS" "ERROR"
                $allGood = $false
            }
        } catch {
            Write-Log "$($req.Name) - NERASTAS: $($_.Exception.Message)" "ERROR"
            $allGood = $false
        }
    }
    
    return $allGood
}

function Start-Training {
    param([string]$Mode, [string]$PlayerName, [int]$Games)
    
    Write-Log "Paleidziame treniruote: Mode=$Mode, Player=$PlayerName, Games=$Games" "INFO"
    
    # Nustatome zaidimu skaiciu pagal rezima
    switch ($Mode) {
        "quick" { $Games = 5 }
        "normal" { $Games = 10 }
        "intensive" { $Games = 20 }
    }
    
    if (-not $PlayerName) {
        $PlayerName = Read-Host "Iveskite savo varda"
        if (-not $PlayerName) {
            $PlayerName = "Anonimas"
        }
    }
    
    Write-Host "Rezimas: $Mode" -ForegroundColor Cyan
    Write-Host "Zaidejas: $PlayerName" -ForegroundColor Cyan
    Write-Host "Zaidimu skaicius: $Games" -ForegroundColor Cyan
    Write-Host ""
    
    try {
        # Paleidziame Python treniruotes skripta
        Write-Host "Paleidziame treniruote..." -ForegroundColor Blue
        Write-Log "Vykdome komanda: python simple_spin_go_trainer.py --player $PlayerName --games $Games" "INFO"
        
        $output = & python simple_spin_go_trainer.py --player $PlayerName --games $Games 2>&1
        Write-Host $output
        
        if ($LASTEXITCODE -eq 0) {
            Write-Log "Treniruote baigta sekmingai" "SUCCESS"
            Write-Host "Treniruote baigta sekmingai!" -ForegroundColor Green
        } else {
            Write-Log "Treniruote baigta su klaida" "ERROR"
            Write-Host "Treniruote baigta su klaida" -ForegroundColor Red
        }
        
    } catch {
        Write-Log "Klaida paleidziant treniruote: $($_.Exception.Message)" "ERROR"
        Write-Host "Klaida paleidziant treniruote: $($_.Exception.Message)" -ForegroundColor Red
    }
}

function Show-Statistics {
    Write-Log "Perziurime statistikas" "INFO"
    
    try {
        Write-Host "Perziurime statistikas..." -ForegroundColor Blue
        
        # Paleidziame Python skripta ir perduodame isvesti
        $output = & python simple_spin_go_trainer.py --statistics 2>&1
        Write-Host $output
        
        if ($LASTEXITCODE -eq 0) {
            Write-Log "Statistikos parodytos sekmingai" "SUCCESS"
            Write-Host "Statistikos parodytos sekmingai" -ForegroundColor Green
        } else {
            Write-Log "Klaida rodant statistikas" "ERROR"
            Write-Host "Klaida rodant statistikas" -ForegroundColor Red
        }
        
    } catch {
        Write-Log "Klaida rodant statistikas: $($_.Exception.Message)" "ERROR"
        Write-Host "Klaida rodant statistikas: $($_.Exception.Message)" -ForegroundColor Red
    }
}

# Pagrindine logika
try {
    Show-Header
    
    if ($Help) {
        Show-Help
        exit 0
    }
    
    # Tikriname reikalingas priklausomybes
    if (-not (Test-Requirements)) {
        Write-Log "Reikalingos priklausomybes nerastos" "ERROR"
        Write-Host "Reikalingos priklausomybes nerastos" -ForegroundColor Red
        Write-Host "Idiekite Python ir bandykite dar karta" -ForegroundColor Yellow
        exit 1
    }
    
    # Tikriname ar Python skriptas egzistuoja
    if (-not (Test-Path "simple_spin_go_trainer.py")) {
        Write-Log "simple_spin_go_trainer.py failas nerastas" "ERROR"
        Write-Host "Treniruotes failas nerastas: simple_spin_go_trainer.py" -ForegroundColor Red
        exit 1
    }
    
    # Paleidziame atitinkama rezima
    if ($Mode -eq "statistics") {
        Show-Statistics
    } else {
        if (-not $PlayerName) {
            $PlayerName = Read-Host "Iveskite savo varda"
            if (-not $PlayerName) {
                $PlayerName = "Anonimas"
            }
        }
        
        Start-Training -Mode $Mode -PlayerName $PlayerName -Games $Games
    }
    
} catch {
    Write-Log "Kritine klaida: $($_.Exception.Message)" "ERROR"
    Write-Host "Kritine klaida: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Patikrinkite log faila: $LogFile" -ForegroundColor Yellow
    exit 1
} finally {
    Write-Log "Skriptas baige darba" "INFO"
    Write-Host "`nIsamusi logai issaugoti: $LogFile" -ForegroundColor Gray
}
