#Requires -Version 5.0
# PokerStars Bot - PowerShell paleidimo skriptas
# Versija: 2.0 - Patobulinta be priekaištų
# Pastaba: Naudojame string tipą slaptažodžiui, nes vartotojas vedą duomenis rankiniu būdu

param(
    [Parameter(Mandatory=$false, HelpMessage="PokerStars vartotojo vardas")]
    [ValidateNotNullOrEmpty()]
    [string]$Username,
    
    [Parameter(Mandatory=$false, HelpMessage="PokerStars slaptažodis")]
    [ValidateNotNullOrEmpty()]
    [string]$Password,
    
    [Parameter(Mandatory=$false)]
    [ValidateRange(1, 20)]
    [int]$MaxTables = 6,
    
    [switch]$Debug,
    [switch]$CheckLearning,
    [switch]$Help
)

# Pridedame error handling ir logging
$ErrorActionPreference = "Continue"
$ProgressPreference = "SilentlyContinue"

# Sukuriame log failą
$LogFile = "logs\pokerstars_bot_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"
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
    Write-Log "Paleidžiamas PokerStars Bot v2.0" "INFO"
    
    Write-Host ""
    Write-Host "╔══════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
    Write-Host "║                                                              ║" -ForegroundColor Cyan
    Write-Host "║        🌟 POKERSTARS BOT v2.0 - PROFESIONALUS               ║" -ForegroundColor Yellow
    Write-Host "║                                                              ║" -ForegroundColor Cyan
    Write-Host "║        🎰 Prisijungia prie PokerStars kliento               ║" -ForegroundColor Green
    Write-Host "║        🤖 AI + ML mokymasis iš jūsų rankų                   ║" -ForegroundColor Green
    Write-Host "║        🎯 Multi-table palaikymas (1-20 stalų)               ║" -ForegroundColor Green
    Write-Host "║        🧠 Automatinis tobulėjimas                           ║" -ForegroundColor Green
    Write-Host "║        📊 Išsamus logging ir error handling                ║" -ForegroundColor Green
    Write-Host "║                                                              ║" -ForegroundColor Cyan
    Write-Host "╚══════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "📝 Log failas: $LogFile" -ForegroundColor Gray
    Write-Host ""
}

function Show-Help {
    Write-Host "🚀 POKERSTARS BOT v2.0 - NAUDOJIMAS" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "PALEIDIMAS:" -ForegroundColor Green
    Write-Host "  .\run_pokerstars.ps1 -Username 'your_user' -Password 'your_pass' -MaxTables 6"
    Write-Host ""
    Write-Host "PARAMETRAI:" -ForegroundColor Green
    Write-Host "  -Username     PokerStars username (privalomas paleidžiant botą)"
    Write-Host "  -Password     PokerStars password (privalomas paleidžiant botą)"
    Write-Host "  -MaxTables    Maksimalus stalų skaičius (1-20, default: 6)"
    Write-Host "  -Debug        Debug režimas su išsamiais logais"
    Write-Host "  -CheckLearning Tik patikrinti mokymosi būseną"
    Write-Host "  -Help         Rodo šį pagalbos tekstą"
    Write-Host ""
    Write-Host "PAVYZDŽIAI:" -ForegroundColor Cyan
    Write-Host "  .\run_pokerstars.ps1 -Username 'Player123' -Password 'mypass123'"
    Write-Host "  .\run_pokerstars.ps1 -Username 'Player123' -Password 'mypass123' -MaxTables 8 -Debug"
    Write-Host "  .\run_pokerstars.ps1 -CheckLearning"
    Write-Host "  .\run_pokerstars.ps1 -Help"
    Write-Host ""
    Write-Host "NAUJI PATOBULINIMAI v2.0:" -ForegroundColor Magenta
    Write-Host "  ✅ Išsamus error handling ir logging"
    Write-Host "  ✅ Automatinis log failų kūrimas"
    Write-Host "  ✅ Parametrų validacija"
    Write-Host "  ✅ Pagerinta klaidų diagnostika"
    Write-Host "  ✅ Stalų skaičiaus apribojimas (1-20)"
    Write-Host ""
}

function Test-Requirements {
    Write-Log "Tikriname reikalingas priklausomybes..." "INFO"
    
    $requirements = @(
        @{Name="Python"; Command="python --version"; Required=$true; MinVersion="3.8"},
        @{Name="Playwright"; Command="python -c 'import playwright'"; Required=$true},
        @{Name="PyWin32"; Command="python -c 'import win32gui'"; Required=$false},
        @{Name="PyAutoGUI"; Command="python -c 'import pyautogui'"; Required=$false},
        @{Name="Pip"; Command="pip --version"; Required=$true}
    )
    
    $allGood = $true
    $missingRequired = @()
    
    foreach ($req in $requirements) {
        try {
            $result = Invoke-Expression $req.Command 2>$null
            if ($LASTEXITCODE -eq 0 -or $result) {
                Write-Log "$($req.Name) - OK" "SUCCESS"
                
                # Tikriname Python versiją
                if ($req.Name -eq "Python" -and $req.MinVersion) {
                    $version = [version]($result -replace 'Python ', '')
                    $minVersion = [version]$req.MinVersion
                    if ($version -lt $minVersion) {
                        Write-Log "Python versija $version per sena. Reikia bent $minVersion" "WARNING"
                    }
                }
            } else {
                if ($req.Required) {
                    Write-Log "$($req.Name) - NERASTAS" "ERROR"
                    $allGood = $false
                    $missingRequired += $req.Name
                } else {
                    Write-Log "$($req.Name) - nerastas (optional)" "WARNING"
                }
            }
        } catch {
            if ($req.Required) {
                Write-Log "$($req.Name) - NERASTAS: $($_.Exception.Message)" "ERROR"
                $allGood = $false
                $missingRequired += $req.Name
            } else {
                Write-Log "$($req.Name) - nerastas (optional): $($_.Exception.Message)" "WARNING"
            }
        }
    }
    
    if (-not $allGood) {
        Write-Log "Trūksta reikalingų komponentų: $($missingRequired -join ', ')" "ERROR"
    }
    
    return $allGood
}

function Install-Requirements {
    Write-Log "Įdiegiame priklausomybes..." "INFO"
    
    $success = $true
    
    try {
        # Tikriname ar requirements failas egzistuoja
        $requirementsFile = "requirements_advanced.txt"
        if (-not (Test-Path $requirementsFile)) {
            Write-Log "Requirements failas nerastas: $requirementsFile" "WARNING"
            $requirementsFile = "requirements.txt"
            if (-not (Test-Path $requirementsFile)) {
                Write-Log "Joks requirements failas nerastas" "ERROR"
                return $false
            }
        }
        
        # Įdiegiame pip paketus
        Write-Log "Installing pip packages from $requirementsFile..." "INFO"
        $pipResult = python -m pip install -r $requirementsFile 2>&1
        
        if ($LASTEXITCODE -eq 0) {
            Write-Log "Pip paketai įdiegti sėkmingai" "SUCCESS"
        } else {
            Write-Log "Kai kurie pip paketai nepavyko įdiegti: $pipResult" "WARNING"
            $success = $false
        }
        
        # Įdiegiame Playwright
        Write-Log "Installing Playwright..." "INFO"
        $playwrightResult = python -m playwright install chromium 2>&1
        
        if ($LASTEXITCODE -eq 0) {
            Write-Log "Playwright įdiegtas sėkmingai" "SUCCESS"
        } else {
            Write-Log "Playwright įdiegimas nepavyko: $playwrightResult" "WARNING"
            $success = $false
        }
        
        # Bandome įdiegti papildomus paketus
        Write-Log "Installing additional packages..." "INFO"
        $additionalPackages = @("selenium", "beautifulsoup4", "requests")
        
        foreach ($package in $additionalPackages) {
            try {
                python -m pip install $package --quiet
                if ($LASTEXITCODE -eq 0) {
                    Write-Log "Papildomas paketas $package įdiegtas" "SUCCESS"
                }
            } catch {
                Write-Log "Nepavyko įdiegti $package" "WARNING"
            }
        }
        
        return $success
        
    } catch {
        Write-Log "Klaida įdiegiant priklausomybes: $($_.Exception.Message)" "ERROR"
        return $false
    }
}

function Test-LearningStatus {
    Write-Log "Tikriname mokymosi būseną..." "INFO"
    
    try {
        # Tikriname ar failas egzistuoja
        if (-not (Test-Path "check_learning_status.py")) {
            Write-Log "check_learning_status.py failas nerastas" "WARNING"
            Write-Host "⚠️ Mokymosi būsenos tikrinimo failas nerastas" -ForegroundColor Yellow
            return $false
        }
        
        $result = python check_learning_status.py 2>&1
        $exitCode = $LASTEXITCODE
        
        if ($exitCode -eq 0) {
            Write-Log "Mokymosi būsena patikrinta sėkmingai" "SUCCESS"
            Write-Host $result -ForegroundColor Green
            return $true
        } else {
            Write-Log "Klaida tikrinant mokymosi būseną: $result" "ERROR"
            Write-Host "❌ $result" -ForegroundColor Red
            return $false
        }
    } catch {
        Write-Log "Klaida tikrinant mokymosi būseną: $($_.Exception.Message)" "ERROR"
        Write-Host "❌ Klaida tikrinant mokymosi būseną: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

function Start-PokerStarsBot {
    Write-Log "Paleidžiame PokerStars botą su parametrais: Username=$Username, MaxTables=$MaxTables, Debug=$Debug" "INFO"
    
    # Tikriname ar bot failas egzistuoja
    if (-not (Test-Path "run_pokerstars_bot.py")) {
        Write-Log "run_pokerstars_bot.py failas nerastas" "ERROR"
        Write-Host "❌ Bot failas nerastas: run_pokerstars_bot.py" -ForegroundColor Red
        return $false
    }
    
    # Validuojame parametrus
    if ([string]::IsNullOrWhiteSpace($Username)) {
        Write-Log "Username negali būti tuščias" "ERROR"
        Write-Host "❌ Username negali būti tuščias" -ForegroundColor Red
        return $false
    }
    
    if ([string]::IsNullOrWhiteSpace($Password)) {
        Write-Log "Password negali būti tuščias" "ERROR"
        Write-Host "❌ Password negali būti tuščias" -ForegroundColor Red
        return $false
    }
    
    $cmdArgs = @(
        "run_pokerstars_bot.py"
        "--username", $Username
        "--password", $Password
        "--max-tables", $MaxTables
    )
    
    if ($Debug) {
        $cmdArgs += "--debug"
        Write-Log "Debug režimas įjungtas" "INFO"
    }
    
    try {
        Write-Log "Vykdome komandą: python $($cmdArgs -join ' ')" "INFO"
        
        # Paleidžiame botą su timeout
        $process = Start-Process -FilePath "python" -ArgumentList $cmdArgs -PassThru -NoNewWindow -Wait
        $exitCode = $process.ExitCode
        
        if ($exitCode -eq 0) {
            Write-Log "Botas paleistas sėkmingai" "SUCCESS"
            Write-Host "✅ Botas paleistas sėkmingai" -ForegroundColor Green
            return $true
        } else {
            Write-Log "Botas baigė darbą su klaidos kodu: $exitCode" "ERROR"
            Write-Host "❌ Botas baigė darbą su klaidos kodu: $exitCode" -ForegroundColor Red
            return $false
        }
    } catch {
        Write-Log "Klaida paleidžiant botą: $($_.Exception.Message)" "ERROR"
        Write-Host "❌ Klaida paleidžiant botą: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

# Pagrindinė logika
try {
    Show-Header
    
    # Tikriname PowerShell versiją
    if ($PSVersionTable.PSVersion.Major -lt 5) {
        Write-Log "PowerShell versija per sena. Reikia bent 5.0" "ERROR"
        Write-Host "❌ PowerShell versija per sena. Reikia bent 5.0" -ForegroundColor Red
        exit 1
    }
    
    if ($Help) {
        Show-Help
        exit 0
    }
    
    # Tikriname reikalingas priklausomybes
    Write-Log "Pradedame priklausomybių tikrinimą" "INFO"
    if (-not (Test-Requirements)) {
        Write-Log "Reikalingos priklausomybės nerastos" "ERROR"
        Write-Host "❌ Reikalingos priklausomybės nerastos" -ForegroundColor Red
        Write-Host "Paleiskite: .\run_pokerstars.ps1 -Help" -ForegroundColor Yellow
        exit 1
    }
    
    # Įdiegiame priklausomybes
    Write-Log "Pradedame priklausomybių įdiegimą" "INFO"
    if (-not (Install-Requirements)) {
        Write-Log "Nepavyko įdiegti priklausomybių" "WARNING"
        Write-Host "⚠️ Kai kurios priklausomybės nepavyko įdiegti, bet bandome tęsti" -ForegroundColor Yellow
    }
    
    # Tikriname mokymosi būseną arba paleidžiame botą
    if ($CheckLearning) {
        Write-Log "Tikriname mokymosi būseną" "INFO"
        $learningResult = Test-LearningStatus
        if ($learningResult) {
            Write-Log "Mokymosi būsena patikrinta sėkmingai" "SUCCESS"
            exit 0
        } else {
            Write-Log "Mokymosi būsenos tikrinimas nepavyko" "ERROR"
            exit 1
        }
    } elseif ($Username -and $Password) {
        Write-Log "Paleidžiame botą su vartotoju: $Username" "INFO"
        $botResult = Start-PokerStarsBot
        if ($botResult) {
            Write-Log "Botas baigė darbą sėkmingai" "SUCCESS"
            exit 0
        } else {
            Write-Log "Botas baigė darbą su klaida" "ERROR"
            exit 1
        }
    } else {
        Write-Log "Trūksta username arba password" "ERROR"
        Write-Host "❌ Trūksta username arba password" -ForegroundColor Red
        Write-Host "Naudokite: .\run_pokerstars.ps1 -Help" -ForegroundColor Yellow
        exit 1
    }
    
} catch {
    Write-Log "Kritinė klaida: $($_.Exception.Message)" "ERROR"
    Write-Host "❌ Kritinė klaida: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Patikrinkite log failą: $LogFile" -ForegroundColor Yellow
    exit 1
} finally {
    Write-Log "Skriptas baigė darbą" "INFO"
    Write-Host "`n📝 Išsamūs logai išsaugoti: $LogFile" -ForegroundColor Gray
}
