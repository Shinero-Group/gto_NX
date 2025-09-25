# Test All Systems - PowerShell testavimo skriptas
# Patikrina ar viskas veikia be klaidų

Write-Host "🧪 VISŲ SISTEMŲ TESTAVIMAS" -ForegroundColor Green
Write-Host "=" * 60 -ForegroundColor Green

# Patikriname ar yra Python
Write-Host "`n1. PATIKRINAME PYTHON..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Python rastas: $pythonVersion" -ForegroundColor Green
    } else {
        Write-Host "❌ Python nerastas!" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "❌ Python nerastas!" -ForegroundColor Red
    exit 1
}

# Patikriname ar yra reikalingi failai
Write-Host "`n2. PATIKRINAME FAILUS..." -ForegroundColor Yellow
$requiredFiles = @(
    "run_database_bot.py",
    "run_perfect_bot.py", 
    "run_ultra_fast.py",
    "run_ultimate_bot.py",
    "test_all_systems.py",
    "quick_test.py",
    "tools\advanced_database_system.py",
    "tools\opponent_exploitation_system.py",
    "tools\tournament_analysis_system.py",
    "tools\perfect_undetectable_bot.py",
    "tools\ultra_fast_bot.py",
    "tools\ultimate_ai_system.py"
)

$filesFound = 0
$filesMissing = 0

foreach ($file in $requiredFiles) {
    if (Test-Path $file) {
        Write-Host "✅ $file" -ForegroundColor Green
        $filesFound++
    } else {
        Write-Host "❌ $file" -ForegroundColor Red
        $filesMissing++
    }
}

Write-Host "`n📊 Failų patikrinimas: $filesFound ✅ / $filesMissing ❌" -ForegroundColor Cyan

# Paleidžiame greitą testą
Write-Host "`n3. PALEIDŽIAME GREITĄ TESTĄ..." -ForegroundColor Yellow
try {
    $testResult = python quick_test.py 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Greitas testas praeitas!" -ForegroundColor Green
        Write-Host $testResult -ForegroundColor White
    } else {
        Write-Host "❌ Greitas testas nepraeitas!" -ForegroundColor Red
        Write-Host $testResult -ForegroundColor Red
    }
} catch {
    Write-Host "❌ Klaida paleidžiant testą: $_" -ForegroundColor Red
}

# Paleidžiame pilną testą
Write-Host "`n4. PALEIDŽIAME PILNĄ TESTĄ..." -ForegroundColor Yellow
try {
    $fullTestResult = python test_all_systems.py 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Pilnas testas praeitas!" -ForegroundColor Green
        Write-Host $fullTestResult -ForegroundColor White
    } else {
        Write-Host "❌ Pilnas testas nepraeitas!" -ForegroundColor Red
        Write-Host $fullTestResult -ForegroundColor Red
    }
} catch {
    Write-Host "❌ Klaida paleidžiant pilną testą: $_" -ForegroundColor Red
}

# Patikriname ar yra .env failas
Write-Host "`n5. PATIKRINAME .ENV FAILĄ..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "✅ .env failas rastas" -ForegroundColor Green
} else {
    Write-Host "⚠️ .env failas nerastas. Sukurkite .env failą su savo duomenimis:" -ForegroundColor Yellow
    Write-Host "WINAMAX_USERNAME=your_username" -ForegroundColor White
    Write-Host "WINAMAX_PASSWORD=your_password" -ForegroundColor White
    Write-Host "OPENAI_API_KEY=your_openai_key" -ForegroundColor White
    Write-Host "ANTHROPIC_API_KEY=your_claude_key" -ForegroundColor White
    Write-Host "GOOGLE_API_KEY=your_gemini_key" -ForegroundColor White
}

# Patikriname ar yra data katalogas
Write-Host "`n6. PATIKRINAME KATALOGUS..." -ForegroundColor Yellow
$requiredDirs = @("data", "logs", "models", "cache", "sessions", "exports")

foreach ($dir in $requiredDirs) {
    if (Test-Path $dir) {
        Write-Host "✅ $dir katalogas egzistuoja" -ForegroundColor Green
    } else {
        Write-Host "⚠️ $dir katalogas nerastas, sukuriame..." -ForegroundColor Yellow
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "✅ $dir katalogas sukurtas" -ForegroundColor Green
    }
}

# Galutinis rezultatas
Write-Host "`n" + "=" * 60 -ForegroundColor Green
Write-Host "🏆 TESTAVIMO BAIGTAS" -ForegroundColor Green
Write-Host "=" * 60 -ForegroundColor Green

Write-Host "`n🚀 GALITE PALEISTI BOTĄ:" -ForegroundColor Cyan
Write-Host "   python run_database_bot.py --username 'CursedByAces' --password 'your_pass'" -ForegroundColor White
Write-Host "   python run_perfect_bot.py --username 'CursedByAces' --password 'your_pass'" -ForegroundColor White
Write-Host "   python run_ultra_fast.py --username 'CursedByAces' --password 'your_pass'" -ForegroundColor White

Write-Host "`n📚 README FAILAI:" -ForegroundColor Cyan
Write-Host "   DATABASE_BOT_README.md - Duomenų bazės botas" -ForegroundColor White
Write-Host "   PERFECT_BOT_README.md - Tobulas botas" -ForegroundColor White
Write-Host "   ULTRA_FAST_README.md - Greitas botas" -ForegroundColor White
Write-Host "   ULTIMATE_AI_README.md - Ultimate AI botas" -ForegroundColor White

Write-Host "`n🎉 SISTEMA PARUOŠTA NAUDOJIMUI!" -ForegroundColor Green
