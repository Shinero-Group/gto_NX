# Spin and Go Poker Bot - PowerShell Paleidimo Skriptas
# Windows PowerShell skriptas botui paleisti

param(
    [string]$Username = "",
    [string]$Password = "",
    [int]$MaxTables = 6,
    [switch]$Analyze,
    [switch]$Stats,
    [switch]$Test,
    [switch]$Help
)

# Spalvų funkcijos
function Write-ColorOutput($ForegroundColor) {
    $fc = $host.UI.RawUI.ForegroundColor
    $host.UI.RawUI.ForegroundColor = $ForegroundColor
    if ($args) {
        Write-Output $args
    } else {
        $input | Write-Output
    }
    $host.UI.RawUI.ForegroundColor = $fc
}

function Show-Header {
    Write-ColorOutput Cyan @"
🎰 Spin and Go Poker Bot
========================
Profesionalus pokerio botas Winamax Expresso turnyrų formatui
"@
}

function Show-Help {
    Write-ColorOutput Yellow @"
Naudojimas:
  .\run_spin_go.ps1 -Username "your_user" -Password "your_pass" -MaxTables 6
  .\run_spin_go.ps1 -Analyze "path\to\hands\*.txt"
  .\run_spin_go.ps1 -Stats
  .\run_spin_go.ps1 -Test

Parametrai:
  -Username     Winamax vartotojo vardas
  -Password     Winamax slaptažodis
  -MaxTables    Maksimalus stalų skaičius (default: 6)
  -Analyze      Analizuoti rankų failus
  -Stats        Rodyti statistikas
  -Test         Paleisti testus
  -Help         Rodyti šią pagalbą

Pavyzdžiai:
  .\run_spin_go.ps1 -Username "CursedByAces" -Password "mypass" -MaxTables 8
  .\run_spin_go.ps1 -Analyze "C:\Users\P-Mac\AppData\Roaming\winamax\documents\accounts\CursedByAces\history\120g\*.txt"
  .\run_spin_go.ps1 -Stats
"@
}

function Test-Requirements {
    Write-ColorOutput Blue "🔍 Tikriname reikalingas priklausomybes..."
    
    # Tikriname Python
    try {
        $pythonVersion = python --version 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-ColorOutput Green "✅ Python: $pythonVersion"
        } else {
            Write-ColorOutput Red "❌ Python nerastas. Įdiekite Python 3.8+"
            return $false
        }
    } catch {
        Write-ColorOutput Red "❌ Python nerastas. Įdiekite Python 3.8+"
        return $false
    }
    
    # Tikriname pip
    try {
        $pipVersion = pip --version 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-ColorOutput Green "✅ pip: $pipVersion"
        } else {
            Write-ColorOutput Red "❌ pip nerastas"
            return $false
        }
    } catch {
        Write-ColorOutput Red "❌ pip nerastas"
        return $false
    }
    
    # Tikriname ar yra requirements failas
    if (Test-Path "requirements_spin_go.txt") {
        Write-ColorOutput Green "✅ Requirements failas egzistuoja"
    } else {
        Write-ColorOutput Red "❌ requirements_spin_go.txt nerastas"
        return $false
    }
    
    # Tikriname ar yra pagrindinis bot failas
    if (Test-Path "run_spin_go_bot.py") {
        Write-ColorOutput Green "✅ Bot failas egzistuoja"
    } else {
        Write-ColorOutput Red "❌ run_spin_go_bot.py nerastas"
        return $false
    }
    
    return $true
}

function Install-Requirements {
    Write-ColorOutput Blue "📦 Įdiegiame priklausomybes..."
    
    try {
        # Įdiegiame pip paketus
        pip install -r requirements_spin_go.txt
        if ($LASTEXITCODE -eq 0) {
            Write-ColorOutput Green "✅ Pip paketai įdiegti"
        } else {
            Write-ColorOutput Red "❌ Klaida įdiegiant pip paketus"
            return $false
        }
        
        # Įdiegiame Playwright
        playwright install chromium
        if ($LASTEXITCODE -eq 0) {
            Write-ColorOutput Green "✅ Playwright įdiegtas"
        } else {
            Write-ColorOutput Red "❌ Klaida įdiegiant Playwright"
            return $false
        }
        
        return $true
    } catch {
        Write-ColorOutput Red "❌ Klaida įdiegiant priklausomybes: $_"
        return $false
    }
}

function Start-Bot {
    param(
        [string]$Username,
        [string]$Password,
        [int]$MaxTables
    )
    
    Write-ColorOutput Blue "🚀 Paleidžiame Spin and Go botą..."
    Write-ColorOutput Yellow "Username: $Username"
    Write-ColorOutput Yellow "Max Tables: $MaxTables"
    Write-ColorOutput Yellow "Paspauskite Ctrl+C kad sustabdyti..."
    
    try {
        python run_spin_go_bot.py --username $Username --password $Password --max-tables $MaxTables
    } catch {
        Write-ColorOutput Red "❌ Klaida paleidžiant botą: $_"
    }
}

function Start-Analysis {
    Write-ColorOutput Blue "📊 Analizuojame rankas..."
    
    # Gauname rankų failus
    $handFiles = @()
    $handPath = "C:\Users\P-Mac\AppData\Roaming\winamax\documents\accounts\CursedByAces\history\120g\"
    
    if (Test-Path $handPath) {
        $handFiles = Get-ChildItem -Path $handPath -Filter "*.txt" | Select-Object -First 5 | ForEach-Object { $_.FullName }
        Write-ColorOutput Green "✅ Rasta $($handFiles.Count) rankų failų"
    } else {
        Write-ColorOutput Yellow "⚠️ Rankų failų katalogas nerastas: $handPath"
        Write-ColorOutput Yellow "   Naudokite -Analyze parametrą su failų keliais"
        return
    }
    
    try {
        $fileList = $handFiles -join " "
        python run_spin_go_bot.py --analyze $fileList
    } catch {
        Write-ColorOutput Red "❌ Klaida analizuojant rankas: $_"
    }
}

function Show-Stats {
    Write-ColorOutput Blue "📈 Rodome statistikas..."
    
    try {
        python run_spin_go_bot.py --stats
    } catch {
        Write-ColorOutput Red "❌ Klaida rodant statistikas: $_"
    }
}

function Start-Tests {
    Write-ColorOutput Blue "🧪 Paleidžiame testus..."
    
    try {
        python test_spin_go_bot.py
    } catch {
        Write-ColorOutput Red "❌ Klaida paleidžiant testus: $_"
    }
}

# Pagrindinė logika
Show-Header

if ($Help) {
    Show-Help
    exit 0
}

# Tikriname reikalingas priklausomybes
if (-not (Test-Requirements)) {
    Write-ColorOutput Red "❌ Reikalingos priklausomybės nerastos"
    Write-ColorOutput Yellow "Paleiskite: .\run_spin_go.ps1 -Test"
    exit 1
}

# Įdiegiame priklausomybes
if (-not (Install-Requirements)) {
    Write-ColorOutput Red "❌ Nepavyko įdiegti priklausomybių"
    exit 1
}

# Paleidžiame atitinkamą funkciją
if ($Test) {
    Start-Tests
} elseif ($Stats) {
    Show-Stats
} elseif ($Analyze) {
    Start-Analysis
} elseif ($Username -and $Password) {
    Start-Bot -Username $Username -Password $Password -MaxTables $MaxTables
} else {
    Write-ColorOutput Red "❌ Trūksta reikalingų parametrų"
    Write-ColorOutput Yellow "Naudokite -Help parametrą pagalbai"
    Show-Help
    exit 1
}

Write-ColorOutput Green "✅ Operacija baigta"
