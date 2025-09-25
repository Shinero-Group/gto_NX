# Spin & Go Poker Bot Simulator

A comprehensive local play-money poker simulator for Spin & Go tournaments. This project provides a complete sandbox environment for developing, testing, and training poker AI agents without any connection to real poker sites or real money.

## ⚠️ SAFETY NOTICE

**This is a play-money simulator only. It does NOT:**
- Connect to or automate real poker platforms (PokerStars, GG Poker, Winamax, etc.)
- Handle real money or real poker site accounts
- Use screen scraping or input automation of external applications
- Provide any hooks to real poker clients

**Everything runs locally in a sandbox "fake money" environment.**

## Features

- **Complete Spin & Go Engine**: 3-player No-Limit Hold'em with configurable blind levels
- **Multiple AI Agents**: Random, Heuristic (TAG), MCCFR, and PPO agents
- **Rich CLI Interface**: Beautiful TUI for watching games in real-time
- **Comprehensive Evaluation**: Statistics, ROI analysis, confidence intervals
- **Training System**: Self-play MCCFR training with progress tracking
- **League System**: Run thousands of tournaments with detailed logging
- **Modular Design**: Clean, typed, and well-tested codebase

## Quick Start

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd spingo-bot
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run a quick test:
```bash
python scripts/watch_one_table.py --p1 heuristic --p2 random --p3 mccfr
```

### Basic Usage

#### Watch a Single Tournament
```bash
python scripts/watch_one_table.py --p1 heuristic --p2 random --p3 mccfr --speed 1.0
```

#### Run a League (10,000 tournaments)
```bash
python scripts/run_local_league.py --tournaments 10000 --log-dir logs
```

#### Train MCCFR Agent
```bash
python scripts/train_mccfr.py --iterations 1000 --games-per-iteration 100
```

## Project Structure

```
spingo-bot/
├── README.md
├── requirements.txt
├── spingo/
│   ├── __init__.py
│   ├── engine/
│   │   ├── cards.py          # Deck, ranks, suits, hand evaluation
│   │   ├── hand_eval.py      # Fast 7-card evaluator with caching
│   │   ├── env.py            # Spin&GoEnv: gymnasium-compatible environment
│   │   ├── rules.py          # Blind levels, payouts, timebanks
│   │   └── state.py          # Immutable game state
│   ├── agents/
│   │   ├── base.py           # Agent interface
│   │   ├── random_agent.py   # Uniform random actions
│   │   ├── heuristic_agent.py # Tight-aggressive baseline
│   │   ├── mccfr_agent.py    # Monte Carlo CFR
│   │   └── ppo_agent.py      # PPO wrapper (optional)
│   ├── features/
│   │   ├── obs_builder.py    # Observation construction
│   │   └── abstractions.py   # Hand strength buckets, position encoding
│   ├── sim/
│   │   ├── tournament.py     # Single tournament runner
│   │   ├── league.py         # Multi-tournament system
│   │   └── eval.py           # Statistics and evaluation
│   ├── ui/
│   │   └── cli.py            # Rich-based TUI
│   └── utils/
│       ├── seed.py
│       └── logging.py        # JSONL game logs, CSV summaries
├── scripts/
│   ├── run_local_league.py   # Run 10k tournaments
│   ├── watch_one_table.py    # Watch single tournament
│   └── train_mccfr.py        # MCCFR training loop
└── tests/
    ├── test_engine.py
    └── test_eval.py
```

## Spin & Go Rules

### Default Configuration
- **Players**: 3
- **Starting Stack**: 500 chips each
- **Blinds**: Start at 10/20, increase every 10 hands
- **Prize**: Winner-takes-all with multiplier (2x, 3x, 5x, 10x, 25x, 100x)
- **Betting**: No-Limit Hold'em with all-ins and side pots
- **Time**: No timebanks in simulation mode

### Customizable Parameters
- Blind structure and increase frequency
- Prize multipliers and weights
- Starting stack sizes
- Number of players (currently 3)
- Betting rules and raise sizes

## Agents

### RandomAgent
- Uniform random selection from legal actions
- Useful baseline for testing

### HeuristicAgent
- Tight-aggressive strategy with hand strength buckets
- Preflop ranges based on position and hand strength
- Postflop play with equity estimation
- Push/fold charts for short stacks

### MCCFRAgent
- Monte Carlo Counterfactual Regret Minimization
- Tabular CFR with hand strength abstraction
- Self-play training capability
- Save/load policy tables

### PPOAgent (Stub)
- Wrapper for stable-baselines3 PPO
- Ready for reinforcement learning integration
- Observation space adaptation

## Usage Examples

### Watch a Tournament
```bash
# Watch heuristic vs random vs MCCFR
python scripts/watch_one_table.py --p1 heuristic --p2 random --p3 mccfr

# Watch at half speed
python scripts/watch_one_table.py --speed 0.5

# Watch only a single hand
python scripts/watch_one_table.py --hand-only
```

### Run League Analysis
```bash
# Run 10,000 tournaments
python scripts/run_local_league.py --tournaments 10000

# Run with specific seed for reproducibility
python scripts/run_local_league.py --tournaments 1000 --seed 42

# Custom log directory
python scripts/run_local_league.py --log-dir results/experiment1
```

### Train MCCFR Agent
```bash
# Basic training
python scripts/train_mccfr.py --iterations 1000

# Advanced training with custom parameters
python scripts/train_mccfr.py \
    --iterations 2000 \
    --games-per-iteration 200 \
    --eval-frequency 100 \
    --save-frequency 200 \
    --model-dir models/experiment1
```

## Evaluation and Statistics

The system provides comprehensive evaluation metrics:

### Agent Performance
- **Win Rate**: Percentage of tournaments won
- **ROI**: Return on investment (chips won vs buy-ins)
- **ITM Rate**: In-the-money percentage
- **Expected Value**: Average chips per tournament
- **Sharpe Ratio**: Risk-adjusted return
- **Confidence Intervals**: 95% CI for win rates

### Tournament Analysis
- **Multiplier Impact**: How different multipliers affect game length and outcomes
- **Position Analysis**: Win rates and performance by position (Button, SB, BB)
- **Hand Statistics**: Average hands per tournament, duration analysis
- **Stack Evolution**: How stack sizes change throughout tournaments

### Example Output
```
AGENT COMPARISON
Agent           Tournaments  Wins  Win Rate  ROI (%)  Avg Chips  Sharpe Ratio
Heuristic       1000         350   0.350     75.0     75.0       2.1
MCCFR           1000         380   0.380     90.0     90.0       2.3
Random          1000         270   0.270     -35.0    -35.0      0.8
```

## Training MCCFR

The MCCFR agent can be trained through self-play:

1. **Self-Play Training**: Agent plays against itself to learn optimal strategies
2. **Opponent Training**: Agent plays against heuristic and random opponents
3. **Evaluation**: Regular evaluation against fixed opponents to track progress
4. **Policy Saving**: Models saved at regular intervals for analysis

### Training Progress
The training script generates:
- **Policy Files**: Saved MCCFR strategies (`.npz` format)
- **Metrics**: Training progress and evaluation results (`.json`)
- **Plots**: Visual progress tracking (`.png`)

### Example Training Command
```bash
python scripts/train_mccfr.py \
    --iterations 1000 \
    --games-per-iteration 100 \
    --eval-frequency 50 \
    --eval-games 100 \
    --save-frequency 100 \
    --model-dir models/mccfr_experiment
```

## Configuration

### Environment Configuration
```python
from spingo.engine.rules import SpinGoConfig

config = SpinGoConfig(
    num_players=3,
    starting_stack=500,
    buy_in=100,
    base_prize=300,
    blind_increase_hands=10
)
```

### Agent Configuration
```python
from spingo.agents.heuristic_agent import HeuristicAgent

agent = HeuristicAgent(
    name="MyAgent",
    tightness=0.7,    # How tight to play (0.0-1.0)
    aggression=0.6    # How aggressive to play (0.0-1.0)
)
```

## Testing

Run the test suite:
```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_engine.py

# Run with coverage
pytest tests/ --cov=spingo
```

## Performance

### Benchmarks
- **League Runner**: 10,000 tournaments in ~5 minutes on modern CPU
- **Hand Evaluation**: ~1,000 hands/second with caching
- **MCCFR Training**: ~100 iterations/hour (varies by parameters)

### Optimization
- Hand evaluation uses lookup tables and caching
- State management is immutable for thread safety
- Observation building is optimized for agent consumption
- Memory usage scales linearly with number of tournaments

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

### Code Style
- Type hints required for all functions
- Docstrings for all public methods
- Unit tests for all new features
- Follow PEP 8 style guidelines

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Inspired by poker AI research and game theory
- Built with modern Python tools (gymnasium, rich, numpy)
- Designed for educational and research purposes

## Disclaimer

This software is for educational and research purposes only. It simulates poker games using play money and does not involve real money or real poker sites. The authors are not responsible for any misuse of this software.
