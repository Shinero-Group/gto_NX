# 🃏 Spin & Go GTO Solver - Profesionali Sistema

**Pažangi 3-žaidėjų Spin & Go pokerio GTO solverio sistema su Counterfactual Regret Minimization (CFR) algoritmu**

## 🎯 Sistemos apžvalga

Ši sistema yra pilnai funkcionali, modulinė Spin & Go GTO solverio implementacija, kuri:
- ✅ **Skaičiuoja Nash equilibrium strategijas** 3-žaidėjų pokerio žaidimams
- ✅ **Naudoja CFR algoritmą** strategijų optimizavimui
- ✅ **Palaiko custom ranges** kiekvienam žaidėjui
- ✅ **Eksportuoja rezultatus** įvairiais formatais
- ✅ **Modulinė architektūra** - lengvai integruojama su kitomis sistemomis
- ✅ **Be ICM logikos** - tik chip EV skaičiavimai
- ✅ **Self-play galimybės** mokymosi ir tobulinimo procesui

## 🚀 Greitas startas

### 1. Instaliacija
```bash
# Instaliuoti priklausomybes
pip install -r requirements_spin_go_gto.txt

# Arba minimalus rinkinys
pip install numpy pandas
```

### 2. Pagrindinis naudojimas
```python
from spin_go_gto import SpinGoSolver, SolverConfig

# Konfigūruoti solver
config = SolverConfig(
    stack_size=2500,      # 25bb
    cfr_iterations=100000,
    verbose=True
)

# Inicializuoti ir spręsti
solver = SpinGoSolver(config)
solver.initialize()
strategies = solver.solve()

# Gauti rezultatus
summary = solver.get_solution_summary()
print(f"Exploitability: {summary['exploitability']:.6f}")
```

### 3. Paleisti demo
```bash
python demo_spin_go_gto.py
```

### 4. Paleisti testus
```bash
python test_spin_go_gto.py
```

## 📁 Sistemos architektūra

```
spin_go_gto/
├── __init__.py              # Package API
├── game_tree.py             # 🌳 Veiksmų medžio struktūra
├── range_manager.py         # 🎯 Range'ų valdymas ir operacijos
├── equity_solver.py         # ⚖️ Multiway equity skaičiavimas
├── strategy_engine.py       # 🧠 CFR algoritmas
├── output_formatter.py      # 📊 Rezultatų eksportas
└── spin_go_solver.py        # 🎮 Pagrindinė solver klasė
```

## 🛠️ Pagrindinės klasės

### SpinGoSolver
Pagrindinė solver klasė, kuri integruoja visus komponentus:

```python
solver = SpinGoSolver(config)
solver.initialize()

# Spręsti su default ranges
strategies = solver.solve()

# Spręsti su custom ranges
strategies = solver.solve_with_ranges({
    "SB": "AA,KK,QQ,AKs,AKo",
    "BB": "AA,KK,QQ,JJ,AKs,AQs,AKo",
    "BTN": "22+,A2s+,K8o+,Q9o+"
})

# Gauti strategiją konkrečiai situacijai
strategy = solver.get_strategy_for_situation(
    player=PlayerPosition.SMALL_BLIND,
    street="preflop",
    pot_size=150,
    current_bet=100
)
```

### SolverConfig
Konfigūracijos parametrai:

```python
config = SolverConfig(
    # Žaidimo parametrai
    stack_size=2500,           # Stack dydis (25bb default)
    small_blind=50,            # Small blind
    big_blind=100,             # Big blind
    
    # CFR parametrai
    cfr_iterations=1000000,    # CFR iteracijų skaičius
    exploration_probability=0.6, # Tyrinėjimo tikimybė
    
    # Performance
    verbose=True,              # Detalus output
    save_intermediate_results=True
)
```

## 🎯 Range'ų formatas

Sistema palaiko įvairius range formatų:

```python
# Pocket pairs
"AA,KK,QQ,JJ"

# Suited/offsuit hands
"AKs,AQs,AJs,AKo,AQo,AJo"

# Plus notation
"22+"        # Visi pocket pairs nuo 22 iki AA
"A2s+"       # Visi suited Ace hands nuo A2s iki AKs
"K8o+"       # Visi offsuit King hands nuo K8o iki KAo

# Kombinuoti formatai
"AA,KK,QQ,AKs,AQs,22+,A2s+,K9o+"
```

## 📊 Rezultatų eksportas

Sistema palaiko įvairius eksporto formatus:

```python
from spin_go_gto import OutputFormat

solver.export_results("output/results", [
    OutputFormat.JSON,        # JSON formatas
    OutputFormat.CSV,         # CSV lentelė
    OutputFormat.POKERSTOVE,  # PokerStove formatas
    OutputFormat.GTO_PLUS,    # GTO+ compatible
    OutputFormat.XML          # XML formatas
])
```

### Sukuriami failai:
- `strategies.json` - Pilni strategijos duomenys
- `strategies.csv` - CSV formatas analizei
- `*_strategy.txt` - PokerStove formatas kiekvienam žaidėjui
- `strategies_gto_plus.json` - GTO+ compatible formatas
- `strategy_report.txt` - Išsamus ataskaitos failas

## 🔍 Strategijų analizė

```python
# Analizuoti žaidėjo strategiją
analysis = solver.analyze_strategy(PlayerPosition.BUTTON)

print(f"Decision nodes: {analysis['total_nodes']}")
print("Action frequencies:")
for action, freq in analysis['overall_actions'].items():
    print(f"  {action}: {freq:.1%}")

# Street breakdown
for street, data in analysis['street_breakdown'].items():
    print(f"{street}: {data['nodes']} nodes")
```

## ⚡ Performance optimizavimas

### Rekomenduojami parametrai

**Greitas testas (1-5 min):**
```python
config = SolverConfig(
    cfr_iterations=10000,
    equity_simulations=1000
)
```

**Vidutinis sprendimas (10-30 min):**
```python
config = SolverConfig(
    cfr_iterations=100000,
    equity_simulations=5000
)
```

**Aukštos kokybės sprendimas (1-3 val):**
```python
config = SolverConfig(
    cfr_iterations=1000000,
    equity_simulations=10000
)
```

## 🔗 Integracija su kitomis sistemomis

### FastAPI integracija
```python
from fastapi import FastAPI
from spin_go_gto import SpinGoSolver, SolverConfig

app = FastAPI()
solver = SpinGoSolver()
solver.initialize()

@app.post("/solve")
async def solve_spot(ranges: dict):
    strategies = solver.solve_with_ranges(ranges)
    return {"strategies": strategies}

@app.get("/strategy/{player}/{street}")
async def get_strategy(player: str, street: str, pot: int, bet: int):
    strategy = solver.get_strategy_for_situation(
        player=PlayerPosition[player.upper()],
        street=street,
        pot_size=pot,
        current_bet=bet
    )
    return {"strategy": strategy}
```

### Bot integracija
```python
class SpinGoBot:
    def __init__(self):
        self.solver = SpinGoSolver()
        self.solver.initialize()
        self.solver.solve()
    
    def get_action(self, game_state):
        strategy = self.solver.get_strategy_for_situation(
            player=game_state.position,
            street=game_state.street,
            pot_size=game_state.pot,
            current_bet=game_state.bet,
            board=game_state.board
        )
        
        # Sample action according to strategy
        return self._sample_action(strategy)
```

## 📈 Rezultatų interpretacija

### Exploitability
- **< 0.001** - Puikus rezultatas (production ready)
- **0.001-0.01** - Geras rezultatas (naudojamas praktikoje)
- **0.01-0.1** - Priimtinas rezultatas (reikia daugiau iteracijų)
- **> 0.1** - Prastas rezultatas (per mažai iteracijų)

### Convergence Rate
- **> 95%** - Puikus konvergavimas
- **80-95%** - Geras konvergavimas
- **< 80%** - Reikia daugiau iteracijų

## 🧪 Testavimas ir validacija

### Unit testai
```bash
python test_spin_go_gto.py
```

### Demo su visomis funkcijomis
```bash
python demo_spin_go_gto.py
```

### Custom testai
```python
from spin_go_gto import SpinGoSolver, SolverConfig

def test_custom_scenario():
    config = SolverConfig(cfr_iterations=5000, verbose=False)
    solver = SpinGoSolver(config)
    solver.initialize()
    
    ranges = {
        "SB": "AA,KK,AKs",
        "BB": "AA,KK,QQ,AKs,AKo",
        "BTN": "22+,A2s+"
    }
    
    strategies = solver.solve_with_ranges(ranges)
    assert len(strategies) > 0
    print("✅ Custom scenario test passed")

test_custom_scenario()
```

## 🔧 Troubleshooting

### Dažni problemos ir sprendimai

**1. Memory Error**
```python
# Sumažinti iteracijas
config = SolverConfig(cfr_iterations=10000)

# Arba sumažinti equity simulations
config = SolverConfig(equity_simulations=1000)
```

**2. Lėtas konvergavimas**
```python
# Padidinti exploration probability
config = SolverConfig(exploration_probability=0.8)

# Arba padidinti iteracijų skaičių
config = SolverConfig(cfr_iterations=500000)
```

**3. Range parsing klaidos**
```python
# Teisingi formatai:
"AA,KK,QQ"           # ✅ Pocket pairs
"AKs,AQs"            # ✅ Suited hands
"AKo,AQo"            # ✅ Offsuit hands
"22+"                # ✅ Plus notation
"A2s+"               # ✅ Suited plus

# Neteisingi formatai:
"AA,KK,QQ,"          # ❌ Extra comma
"AK"                 # ❌ Missing suit designation
"A2s++"              # ❌ Double plus
```

**4. JSON eksporto klaidos**
Sistema automatiškai konvertuoja ActionType į string format, bet jei kyla problemų:
```python
# Naudoti tik JSON eksportą
solver.export_results("output", [OutputFormat.JSON])
```

## 📚 Pavyzdžiai

### 1. Pagrindinis workflow
```python
from spin_go_gto import SpinGoSolver, SolverConfig, PlayerPosition

# 1. Konfigūracija
config = SolverConfig(
    stack_size=2500,
    cfr_iterations=50000,
    verbose=True
)

# 2. Inicializacija
solver = SpinGoSolver(config)
solver.initialize()

# 3. Sprendimas
strategies = solver.solve()

# 4. Analizė
for position in PlayerPosition:
    analysis = solver.analyze_strategy(position)
    print(f"{position.name}: {analysis['total_nodes']} nodes")

# 5. Eksportas
solver.export_results("results")
```

### 2. Custom ranges workflow
```python
# Apibrėžti tight ranges
tight_ranges = {
    "SB": "88+,ATs+,AJo+",
    "BB": "77+,A9s+,ATo+,KQs",
    "BTN": "22+,A2s+,K8s+,Q9s+,J9s+,T8s+,98s,87s,76s,65s,54s,A9o+,KTo+,QJo"
}

solver = SpinGoSolver(SolverConfig(cfr_iterations=25000))
solver.initialize()
strategies = solver.solve_with_ranges(tight_ranges)

# Analizuoti rezultatus
for pos, range_str in tight_ranges.items():
    print(f"{pos} range: {range_str}")
    analysis = solver.analyze_strategy(PlayerPosition[pos.upper() + "_BLIND" if pos != "BTN" else "BUTTON"])
    print(f"  Nodes: {analysis['total_nodes']}")
```

### 3. Situacijos analizė
```python
# Analizuoti konkrečias situacijas
situations = [
    ("SB vs BB preflop", PlayerPosition.SMALL_BLIND, "preflop", 150, 100, []),
    ("BTN on dry board", PlayerPosition.BUTTON, "flop", 300, 200, ["As", "7h", "2c"]),
    ("BB on wet board", PlayerPosition.BIG_BLIND, "turn", 800, 400, ["9h", "8c", "7d", "6s"])
]

solver = SpinGoSolver(SolverConfig(cfr_iterations=10000))
solver.initialize()
solver.solve()

for desc, player, street, pot, bet, board in situations:
    strategy = solver.get_strategy_for_situation(player, street, pot, bet, board)
    print(f"\n{desc}:")
    for action, prob in strategy.items():
        if prob > 0.01:  # Show only significant probabilities
            print(f"  {action}: {prob:.1%}")
```

## 🎓 Algoritmo pagrindai

### CFR (Counterfactual Regret Minimization)
Sistema naudoja CFR algoritmą, kuris:
1. **Simuliuoja** milijonus žaidimų scenarijai
2. **Skaičiuoja regret** kiekvienam veiksmui
3. **Atnaujina strategijas** remiantis regret minimizavimu
4. **Konverguoja** į Nash equilibrium

### Equity skaičiavimas
- **Monte Carlo simuliacijos** tiksliam equity skaičiavimui
- **Hand evaluation** su optimizuotu algoritmu
- **Multiway pots** palaikymas 3-žaidėjų situacijoms
- **Board texture** analizė

### Range valdymas
- **Flexible parsing** įvairių range formatų
- **Conflict detection** tarp žaidėjų kortų
- **Weight management** range tikimybėms
- **Sampling algorithms** efficient hand selection

## 🚀 Ateities plėtros galimybės

### Galimi patobulinimai:
1. **ICM integracija** turnyrinėms situacijoms
2. **Donk betting** strategijų palaikymas
3. **Multi-street optimization** geresniam CFR
4. **Database integration** strategijų saugojimui
5. **Real-time API** live žaidimo palaikymui
6. **Machine learning** features pattern recognition
7. **Visualization tools** strategijų analizei

### Performance optimizacijos:
1. **Multiprocessing** support
2. **GPU acceleration** equity skaičiavimams
3. **Memory optimization** didelėms medžiams
4. **Caching strategies** greiteseniam veikimui

## 📄 Licencija ir naudojimas

MIT License - laisvai naudokite savo projektuose.

### Rekomenduojami naudojimo atvejai:
- ✅ **Poker training** - mokymosi tikslams
- ✅ **Strategy analysis** - range'ų analizei
- ✅ **Bot development** - poker botų kūrimui
- ✅ **Research** - akademiniams tyrimams
- ✅ **Commercial use** - komercinėms sistemoms

## 🤝 Palaikymas ir bendruomenė

### Pagalbos gavimas:
1. Perskaitykite šį README
2. Paleiskite `demo_spin_go_gto.py`
3. Patikrinkite `test_spin_go_gto.py`
4. Peržiūrėkite error logs
5. Sukurkite issue su detaliais

### Prisidėjimas:
1. Fork repository
2. Sukurkite feature branch
3. Pridėkite testus
4. Sukurkite Pull Request

---

## 🎯 Santrauka

**Spin & Go GTO Solver** - tai profesionali, modulinė sistema, kuri:

✅ **Veikia iš karto** - pilnai funkcionali implementacija  
✅ **Modulinė architektūra** - lengvai integruojama  
✅ **CFR algoritmas** - matematiškai pagrįstas  
✅ **Custom ranges** - pilnai konfigūruojama  
✅ **Multiple exports** - įvairūs išvesties formatai  
✅ **Production ready** - paruošta realiam naudojimui  

**Sukurta su ❤️ naudojant pažangius AI algoritmus ir CFR metodologiją**
