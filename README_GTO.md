# GTO Analysis System

Moduliniu principu sukurta pokerio GTO analizės sistema su FastAPI backend'u, skirta equity skaičiavimui ir būsimam solverio integravimui.

## Funkcionalumas

- **Equity skaičiavimas**: Monte Carlo simuliacija pokerio rankų equity
- **Modulinė architektūra**: Lengvai integruojama su tikrais solveriais
- **FastAPI backend**: RESTful API su automatinėmis dokumentacijomis
- **Kortų parsing**: Palaiko įvairius kortų formatavimo būdus
- **Villain range**: Palaiko range notaciją (AA, KK, 22+, AKs, etc.)

## Instaliacija

1. Įdiekite priklausomybes:
```bash
pip install -r requirements_gto.txt
```

2. Paleiskite API serverį:
```bash
python run_gto_api.py
```

3. Atidarykite API dokumentaciją: http://localhost:8000/docs

## Naudojimas

### API Endpoint'ai

#### POST /equity
Apskaičiuoja pokerio equity.

**Request:**
```json
{
  "hero": "AsKh",
  "villain": "AA,KK,QQ",
  "board": "AsKhQc"
}
```

**Response:**
```json
{
  "equity": 0.65,
  "hero_hand": "AsKh",
  "villain_range": "AA,KK,QQ",
  "board": "AsKhQc",
  "simulations": 10000,
  "confidence": 0.95
}
```

#### GET /health
Sveikatos patikrinimas.

#### GET /solvers
Prieinamų solverių sąrašas.

### Pavyzdžiai

```python
import requests

# Equity skaičiavimas
response = requests.post("http://localhost:8000/equity", json={
    "hero": "AsAd",
    "villain": "AA,KK,QQ,JJ,TT",
    "board": "AsKhQc"
})

result = response.json()
print(f"Equity: {result['equity']:.1%}")
```

### Kortų formatavimas

- **Hole cards**: `"AsKh"` (Ace of Spades, King of Hearts)
- **Board**: `"AsKhQc"` (Ace of Spades, King of Hearts, Queen of Clubs)
- **Villain range**: 
  - `"AA,KK,QQ"` - konkretūs rankai
  - `"22+"` - pocket pairs nuo 22 iki AA
  - `"AKs"` - suited AK
  - `"AKo"` - offsuit AK

## Architektūra

### Moduliai

- **`models.py`**: Pydantic modeliai API request/response
- **`card_parser.py`**: Kortų string'ų parsing
- **`equity_calculator.py`**: Monte Carlo equity skaičiavimas
- **`solver_interface.py`**: Abstraktus solverių interface
- **`api.py`**: FastAPI aplikacija

### Būsimas solverių integravimas

Sistema paruošta lengvam solverių integravimui:

```python
from gto_analysis.solver_interface import GTOSolverInterface

class PioSolverIntegration(GTOSolverInterface):
    def calculate_equity(self, hero_cards, villain_range, board):
        # PioSolver integracija
        pass
```

## Testavimas

```bash
# Paleisti testus
python test_gto_api.py

# Pavyzdžiai
python example_gto_usage.py
```

## API Dokumentacija

Paleidus serverį, atidarykite:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Plėtimo galimybės

1. **Tikri solveriai**: PioSolver, GTO+, SimplePostflop integracija
2. **Range analizė**: Detalesnė villain range analizė
3. **Strategy**: Optimalių strategijų rekomendacijos
4. **Database**: Rezultatų saugojimas ir cache'as
5. **WebSocket**: Real-time equity skaičiavimas
