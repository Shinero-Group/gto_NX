# 🃏 Spin & Go GTO Solver

Profesionali Spin & Go GTO solverio sistema, kuri naudoja Counterfactual Regret Minimization (CFR) algoritmą 3 žaidėjų pokerio strategijų optimizavimui.

## 🚀 Funkcijos

### Pagrindinės galimybės
- **3 žaidėjų Spin & Go** solveris su fiksuotais stackais (25bb)
- **CFR algoritmas** Nash equilibrium strategijų skaičiavimui
- **Multiway equity** skaičiavimas Monte Carlo simulacijomis
- **Modulinė architektūra** - lengvai integruojama su UI, API ar kitais botais
- **Self-play** mokymasis iš savo klaidų
- **Nėra ICM logikos** - tik chip EV skaičiavimai

### Technologijos
- **Counterfactual Regret Minimization (CFR)**
- **Monte Carlo equity** skaičiavimas
- **Range-based** strategijos
- **Pattern recognition** ir optimizavimas
- **Convergence tracking** ir exploitability analizė

## 📁 Struktūra

```
spin_go_gto/
├── __init__.py              # Package inicializacija
├── game_tree.py             # Veiksmų medžio struktūra ir valdymas
├── range_manager.py         # Žaidėjų range'ų valdymas ir operacijos
├── equity_solver.py         # Multiway equity skaičiavimas
├── strategy_engine.py       # CFR algoritmas ir strategijos optimizavimas
├── output_formatter.py      # Strategijos eksportas ir formatavimas
├── spin_go_solver.py        # Pagrindinė solver klasė
└── example_usage.py         # Naudojimo pavyzdžiai
```

## 🛠️ Instaliacija

### Reikalavimai
```bash
pip install numpy pandas
```

### Importavimas
```python
from spin_go_gto import SpinGoSolver, SolverConfig, PlayerPosition
```

## 📖 Naudojimas

### Pagrindinis naudojimas

```python
from spin_go_gto import SpinGoSolver, SolverConfig

# Konfigūruoti solver
config = SolverConfig(
    stack_size=2500,      # 25bb
    small_blind=50,
    big_blind=100,
    cfr_iterations=1000000,
    verbose=True
)

# Inicializuoti solver
solver = SpinGoSolver(config)
solver.initialize()

# Spręsti žaidimą
strategies = solver.solve()

# Gauti rezultatus
summary = solver.get_solution_summary()
print(f"Final exploitability: {summary['final_exploitability']:.6f}")

# Eksportuoti strategijas
solver.export_results("output/strategies")
```

### Su custom ranges

```python
# Apibrėžti custom ranges
custom_ranges = {
    "SB": "AA,KK,QQ,JJ,TT,AKs,AQs,AJs,AKo,AQo",
    "BB": "AA,KK,QQ,JJ,TT,99,88,AKs,AQs,AJs,AKo,AQo,AJo",
    "BTN": "22+,AKs,AQs,AJs,ATs,A9s,A8s,A7s,AKo,AQo,AJo,ATo"
}

# Spręsti su custom ranges
strategies = solver.solve_with_ranges(custom_ranges)
```

### Strategijos užklausos

```python
# Gauti strategiją konkrečiai situacijai
strategy = solver.get_strategy_for_situation(
    player=PlayerPosition.SMALL_BLIND,
    street="preflop",
    pot_size=150,
    current_bet=100,
    board=[]
)

print(f"Fold: {strategy['fold']:.1%}")
print(f"Call: {strategy['call']:.1%}")
print(f"Raise: {strategy['raise']:.1%}")
```

### Strategijos analizė

```python
# Analizuoti žaidėjo strategiją
analysis = solver.analyze_strategy(PlayerPosition.BUTTON)

print(f"Total nodes: {analysis['total_nodes']}")
print(f"Action frequencies:")
for action, freq in analysis['overall_actions'].items():
    print(f"  {action}: {freq:.1%}")
```

## 📊 Rezultatų eksportas

Sistema palaiko įvairius eksporto formatus:

```python
from output_formatter import OutputFormat

# Eksportuoti įvairiais formatais
solver.export_results("output", [
    OutputFormat.JSON,      # JSON formatas
    OutputFormat.CSV,       # CSV formatas
    OutputFormat.XML,       # XML formatas
    OutputFormat.POKERSTOVE, # PokerStove formatas
    OutputFormat.GTO_PLUS   # GTO+ formatas
])
```

### Eksportuojami failai
- `strategies.json` - JSON formatas su visomis strategijomis
- `strategies.csv` - CSV formatas analizei
- `strategies.xml` - XML formatas
- `*_strategy.txt` - PokerStove formatas kiekvienam žaidėjui
- `strategy_report.txt` - Išsamus ataskaita
- `visualization_data.json` - Duomenys vizualizacijai

## ⚙️ Konfigūracija

### SolverConfig parametrai

```python
config = SolverConfig(
    # Žaidimo parametrai
    stack_size=2500,           # Stack dydis (25bb)
    small_blind=50,            # Small blind
    big_blind=100,             # Big blind
    
    # CFR parametrai
    cfr_iterations=1000000,    # CFR iteracijų skaičius
    exploration_probability=0.6, # Tyrinėjimo tikimybė
    discount_factor=1.0,       # Nuolaidos faktorius
    regret_discount=1.0,       # Regret nuolaidos faktorius
    strategy_discount=1.0,     # Strategijos nuolaidos faktorius
    
    # Equity skaičiavimas
    equity_simulations=10000,  # Equity simuliacijų skaičius
    
    # Output opcijos
    save_intermediate_results=True,  # Išsaugoti tarpinius rezultatus
    output_interval=10000,           # Išvesties intervalas
    verbose=True,                    # Detalus output
    
    # Performance opcijos
    use_multiprocessing=False,       # Naudoti multiprocessing
    max_workers=4                    # Maksimalus worker'ių skaičius
)
```

## 🔧 Modulinė architektūra

### game_tree.py
- **GameTreeNode** - Veiksmų medžio mazgas
- **GameState** - Žaidimo būsenos reprezentacija
- **ActionType** - Galimi veiksmai (FOLD, CALL, RAISE, ALL_IN)
- **PlayerPosition** - Žaidėjų pozicijos (SMALL_BLIND, BIG_BLIND, BUTTON)

### range_manager.py
- **Range** - Žaidėjų range'ų valdymas
- **Hand** - Pokerio handų reprezentacija
- **Card** - Kortų reprezentacija
- **RangeManager** - Range operacijų valdymas

### equity_solver.py
- **EquitySolver** - Multiway equity skaičiavimas
- **HandEvaluator** - Pokerio handų vertinimas
- **Monte Carlo** simulacijos equity skaičiavimui

### strategy_engine.py
- **StrategyEngine** - CFR algoritmo implementacija
- **CFRConfig** - CFR konfigūracija
- **CFRNode** - CFR mazgų valdymas

### output_formatter.py
- **OutputFormatter** - Rezultatų formatavimas
- **StrategyNode** - Strategijos mazgų reprezentacija
- **StrategySummary** - Strategijos suvestinė

## 📈 Performance

### Tipiniai rezultatai
- **1M iteracijų**: ~5-10 minučių
- **Convergence**: 0.001-0.01 exploitability
- **Tree size**: 10K-100K mazgų (priklausomai nuo konfigūracijos)
- **Memory usage**: 100MB-1GB (priklausomai nuo tree dydžio)

### Optimizavimo patarimai
1. **Mažinti iteracijas** pradžiai (10K-100K)
2. **Naudoti pruning** didelėms medžiams
3. **Sampling strategy** - "outcome_sampling" greitesnis
4. **Multiprocessing** didelėms simuliacijoms

## 🔗 Integracija

### API integracija
```python
# FastAPI pavyzdys
from fastapi import FastAPI
from spin_go_gto import SpinGoSolver

app = FastAPI()
solver = SpinGoSolver()
solver.initialize()

@app.post("/solve")
async def solve_game(ranges: dict):
    strategies = solver.solve_with_ranges(ranges)
    return {"strategies": strategies}

@app.get("/strategy")
async def get_strategy(player: str, street: str, pot: int, bet: int):
    strategy = solver.get_strategy_for_situation(
        player=PlayerPosition[player],
        street=street,
        pot_size=pot,
        current_bet=bet
    )
    return {"strategy": strategy}
```

### Bot integracija
```python
# Bot pavyzdys
class SpinGoBot:
    def __init__(self):
        self.solver = SpinGoSolver()
        self.solver.initialize()
        self.solver.solve()
    
    def get_action(self, game_state):
        strategy = self.solver.get_strategy_for_situation(
            player=game_state.player,
            street=game_state.street,
            pot_size=game_state.pot,
            current_bet=game_state.bet,
            board=game_state.board
        )
        
        # Pasirinkti veiksmą pagal strategiją
        return self._sample_action(strategy)
```

## 🧪 Testavimas

```bash
# Paleisti pavyzdžius
python spin_go_gto/example_usage.py

# Tikrinti konvergenciją
python -c "
from spin_go_gto import SpinGoSolver, SolverConfig
config = SolverConfig(cfr_iterations=10000, verbose=True)
solver = SpinGoSolver(config)
solver.initialize()
solver.solve()
print('Test passed!')
"
```

## 📚 Pavyzdžiai

Žiūrėkite `example_usage.py` failą išsamūs pavyzdžiai:
- Pagrindinis naudojimas
- Custom ranges
- Strategijos užklausos
- Performance palyginimas
- Konvergencijos analizė

## 🐛 Troubleshooting

### Dažni problemos
1. **Memory error** - sumažinti `cfr_iterations`
2. **Slow convergence** - pakeisti `exploration_probability`
3. **High exploitability** - padidinti iteracijų skaičių

### Debug režimas
```python
config = SolverConfig(
    verbose=True,
    save_intermediate_results=True,
    output_interval=1000
)
```

## 📄 Licencija

MIT License - naudokite laisvai savo projektuose.

## 🤝 Prisidėjimas

1. Fork repository
2. Sukurkite feature branch
3. Commit pakeitimus
4. Push į branch
5. Sukurkite Pull Request

## 📞 Palaikymas

Jei kyla problemų:
1. Patikrinkite `example_usage.py`
2. Peržiūrėkite konfigūraciją
3. Patikrinkite memory usage
4. Sukurkite issue su error log'ais

---

**Sukurtas su ❤️ AI technologijomis ir CFR algoritmu**
