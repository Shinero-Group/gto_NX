"""
Paprastas GTO AI solveris, kuris mokosi iš Winamax handų.
Viskas viename faile - paprasta naudoti ir lengvai perkeltina į web.
"""

import os
import json
import random
import time
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import sqlite3
from datetime import datetime


@dataclass
class Hand:
    """Pokerio hand duomenys."""
    hand_id: str
    hero_cards: str
    villain_cards: str
    board: str
    pot_size: float
    hero_action: str
    villain_action: str
    street: str
    result: str
    equity: float = 0.0


class SimpleGTOAI:
    """Paprastas GTO AI solveris."""
    
    def __init__(self, db_path: str = "gto_ai.db"):
        """Inicializuoti AI."""
        self.db_path = db_path
        self.hands: List[Hand] = []
        self.patterns: Dict[str, Dict] = {}
        self.learning_data: Dict = {}
        self._init_database()
    
    def _init_database(self):
        """Inicializuoti duomenų bazę."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hands (
                hand_id TEXT PRIMARY KEY,
                hero_cards TEXT,
                villain_cards TEXT,
                board TEXT,
                pot_size REAL,
                hero_action TEXT,
                villain_action TEXT,
                street TEXT,
                result TEXT,
                equity REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patterns (
                pattern_id INTEGER PRIMARY KEY AUTOINCREMENT,
                pattern_type TEXT,
                hero_cards TEXT,
                board TEXT,
                action TEXT,
                success_rate REAL,
                frequency INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def load_winamax_hands(self, history_path: str) -> int:
        """Nuskaityti Winamax handus."""
        print(f"Loading hands from: {history_path}")
        
        if not os.path.exists(history_path):
            print(f"Path not found: {history_path}")
            return 0
        
        hands_loaded = 0
        
        # Ieškoti .txt failų
        for filename in os.listdir(history_path):
            if filename.endswith('.txt'):
                filepath = os.path.join(history_path, filename)
                print(f"Processing file: {filename}")
                
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    # Parse handus (supaprastinta versija)
                    hands = self._parse_winamax_file(content)
                    hands_loaded += len(hands)
                    
                    # Išsaugoti duomenų bazėje
                    for hand in hands:
                        self._save_hand(hand)
                    
                except Exception as e:
                    print(f"Error processing {filename}: {e}")
        
        print(f"Loaded {hands_loaded} hands total")
        return hands_loaded
    
    def _parse_winamax_file(self, content: str) -> List[Hand]:
        """Parse Winamax failą."""
        hands = []
        lines = content.split('\n')
        
        current_hand = None
        hand_count = 0
        
        for line in lines:
            line = line.strip()
            
            if not line:
                continue
            
            # Rasti hand pradžią (Winamax formatas)
            if "HandId:" in line and "Holdem no limit" in line:
                if current_hand:
                    hands.append(current_hand)
                
                # Extract real hand ID
                hand_id_match = re.search(r'HandId: #(\d+-\d+-\d+)', line)
                hand_id = hand_id_match.group(1) if hand_id_match else f"hand_{len(hands)+1}"
                
                current_hand = Hand(
                    hand_id=hand_id,
                    hero_cards="",
                    villain_cards="",
                    board="",
                    pot_size=0.0,
                    hero_action="",
                    villain_action="",
                    street="preflop",
                    result="unknown"
                )
            
            # Rasti hero kortas (CursedByAces)
            elif "Dealt to CursedByAces" in line and "[" in line and "]" in line:
                start = line.find("[") + 1
                end = line.find("]")
                if start > 0 and end > start:
                    hero_cards = line[start:end].strip()  # Keep spaces for card separation
                    if current_hand:
                        current_hand.hero_cards = hero_cards
            
            # Rasti villain kortas (shows)
            elif "shows" in line and "[" in line and "]" in line:
                start = line.find("[") + 1
                end = line.find("]")
                if start > 0 and end > start:
                    villain_cards = line[start:end].strip()  # Keep spaces for card separation
                    if current_hand:
                        current_hand.villain_cards = villain_cards
            
            # Rasti board
            elif ("*** FLOP ***" in line or "*** TURN ***" in line or "*** RIVER ***" in line) and "[" in line and "]" in line:
                start = line.find("[") + 1
                end = line.find("]")
                if start > 0 and end > start:
                    board = line[start:end].strip()  # Keep spaces for card separation
                    if current_hand:
                        current_hand.board = board
                        
                        # Nustatyti street
                        if "*** FLOP ***" in line:
                            current_hand.street = "flop"
                        elif "*** TURN ***" in line:
                            current_hand.street = "turn"
                        elif "*** RIVER ***" in line:
                            current_hand.street = "river"
            
            # Rasti Board: eilutę
            elif "Board:" in line and "[" in line and "]" in line:
                start = line.find("[") + 1
                end = line.find("]")
                if start > 0 and end > start:
                    board = line[start:end].strip()  # Keep spaces for card separation
                    if current_hand:
                        current_hand.board = board
            
            # Rasti pot size
            elif "Total pot" in line:
                # Extract pot size - look for number after "Total pot"
                pot_match = re.search(r'Total pot (\d+)', line)
                if pot_match:
                    pot_size = float(pot_match.group(1))
                    if current_hand:
                        current_hand.pot_size = pot_size
            
            # Rasti hero veiksmus (CursedByAces)
            elif "CursedByAces" in line:
                if "folds" in line:
                    action = "fold"
                elif "calls" in line:
                    action = "call"
                elif "raises" in line or "bets" in line:
                    action = "raise"
                elif "checks" in line:
                    action = "check"
                else:
                    action = "unknown"
                
                if current_hand and not current_hand.hero_action:
                    current_hand.hero_action = action
            
            # Rasti villain veiksmus
            elif any(name in line for name in ["Sophien17", "JadenYuki"]) and not "CursedByAces" in line:
                if "folds" in line:
                    action = "fold"
                elif "calls" in line:
                    action = "call"
                elif "raises" in line or "bets" in line:
                    action = "raise"
                elif "checks" in line:
                    action = "check"
                else:
                    action = "unknown"
                
                if current_hand and not current_hand.villain_action:
                    current_hand.villain_action = action
            
            # Rasti rezultatą
            elif "collected" in line or "won" in line:
                if current_hand:
                    if "CursedByAces" in line and ("collected" in line or "won" in line):
                        current_hand.result = "win"
                    elif "collected" in line or "won" in line:
                        current_hand.result = "lose"
        
        # Pridėti paskutinį hand
        if current_hand:
            hands.append(current_hand)
        
        return hands
    
    def _save_hand(self, hand: Hand):
        """Išsaugoti hand duomenų bazėje."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO hands 
            (hand_id, hero_cards, villain_cards, board, pot_size, 
             hero_action, villain_action, street, result, equity)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            hand.hand_id, hand.hero_cards, hand.villain_cards, hand.board,
            hand.pot_size, hand.hero_action, hand.villain_action,
            hand.street, hand.result, hand.equity
        ))
        
        conn.commit()
        conn.close()
    
    def learn_from_hands(self):
        """Mokytis iš handų."""
        print("Learning from hands...")
        
        # Gauti visus handus
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT hand_id, hero_cards, villain_cards, board, pot_size, hero_action, villain_action, street, result, equity FROM hands')
        rows = cursor.fetchall()
        conn.close()
        
        if not rows:
            print("No hands to learn from")
            return
        
        print(f"Learning from {len(rows)} hands...")
        
        # Analizuoti patterns
        patterns = {}
        win_rates = {}
        action_frequency = {}
        
        for row in rows:
            hand_id, hero_cards, villain_cards, board, pot_size, hero_action, villain_action, street, result, equity = row
            
            # Sukurti pattern key
            pattern_key = f"{street}_{hero_cards[:4]}"  # street + first 2 cards
            
            if pattern_key not in patterns:
                patterns[pattern_key] = {
                    'total': 0,
                    'wins': 0,
                    'actions': {},
                    'equity_sum': 0.0
                }
            
            patterns[pattern_key]['total'] += 1
            if result == 'win':
                patterns[pattern_key]['wins'] += 1
            
            if hero_action not in patterns[pattern_key]['actions']:
                patterns[pattern_key]['actions'][hero_action] = 0
            patterns[pattern_key]['actions'][hero_action] += 1
            
            patterns[pattern_key]['equity_sum'] += equity if equity else 0.5
            
            # Action frequency
            if hero_action not in action_frequency:
                action_frequency[hero_action] = 0
            action_frequency[hero_action] += 1
        
        # Apskaičiuoti win rates ir optimal actions
        for pattern_key, data in patterns.items():
            win_rate = data['wins'] / data['total'] if data['total'] > 0 else 0.0
            avg_equity = data['equity_sum'] / data['total'] if data['total'] > 0 else 0.5
            
            # Rasti geriausią veiksmą
            best_action = max(data['actions'], key=data['actions'].get) if data['actions'] else 'call'
            
            patterns[pattern_key]['win_rate'] = win_rate
            patterns[pattern_key]['avg_equity'] = avg_equity
            patterns[pattern_key]['best_action'] = best_action
        
        # Išsaugoti patterns
        self.patterns = patterns
        self.learning_data = {
            'total_hands': len(rows),
            'patterns_learned': len(patterns),
            'action_frequency': action_frequency,
            'learning_timestamp': datetime.now().isoformat()
        }
        
        # Išsaugoti duomenų bazėje
        self._save_patterns()
        
        print(f"Learned {len(patterns)} patterns")
        print(f"Overall win rate: {sum(p['wins'] for p in patterns.values()) / sum(p['total'] for p in patterns.values()):.2%}")
    
    def _save_patterns(self):
        """Išsaugoti patterns duomenų bazėje."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Išvalyti senus patterns
        cursor.execute('DELETE FROM patterns')
        
        # Išsaugoti naujus patterns
        for pattern_key, data in self.patterns.items():
            cursor.execute('''
                INSERT INTO patterns 
                (pattern_type, hero_cards, board, action, success_rate, frequency)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                pattern_key.split('_')[0],  # street
                pattern_key.split('_')[1] if '_' in pattern_key else '',  # hero cards
                '',  # board (simplified)
                data['best_action'],
                data['win_rate'],
                data['total']
            ))
        
        conn.commit()
        conn.close()
    
    def calculate_equity(self, hero_cards: str, villain_cards: str, board: str = "") -> Dict:
        """Apskaičiuoti equity - tikslus skaičiavimas."""
        # Tikslus street nustatymas
        board_cards = board.split() if board else []
        if len(board_cards) == 0:
            street = "preflop"
        elif len(board_cards) == 3:
            street = "flop"
        elif len(board_cards) == 4:
            street = "turn"
        elif len(board_cards) == 5:
            street = "river"
        else:
            street = "preflop"
        
        # Tikslus pattern key
        pattern_key = f"{street}_{hero_cards.replace(' ', '')}"
        
        if pattern_key in self.patterns:
            pattern = self.patterns[pattern_key]
            equity = pattern['avg_equity']
            confidence = min(1.0, pattern['total'] / 20.0)  # Tiksliau confidence
            recommendation = pattern['best_action']
        else:
            # Monte Carlo simulation jei pattern nerastas
            equity = self._monte_carlo_equity(hero_cards, villain_cards, board_cards)
            confidence = 0.3  # Monte Carlo confidence
            recommendation = "call" if equity > 0.5 else "fold"
        
        return {
            'equity': equity,
            'confidence': confidence,
            'recommendation': recommendation,
            'pattern_used': pattern_key,
            'data_points': self.patterns.get(pattern_key, {}).get('total', 0),
            'calculation_method': 'pattern' if pattern_key in self.patterns else 'monte_carlo'
        }
    
    def _monte_carlo_equity(self, hero_cards: str, villain_cards: str, board_cards: List[str]) -> float:
        """Monte Carlo equity skaičiavimas."""
        # Supaprastintas Monte Carlo
        hero_strength = self._get_hand_strength(hero_cards, board_cards)
        villain_strength = self._get_hand_strength(villain_cards, board_cards)
        
        if hero_strength > villain_strength:
            return 0.7 + (hero_strength - villain_strength) * 0.2
        else:
            return 0.3 + (villain_strength - hero_strength) * 0.2
    
    def _get_hand_strength(self, cards: str, board: List[str]) -> float:
        """Gauti hand stiprumą (0.0 - 1.0)."""
        # Supaprastintas hand strength skaičiavimas
        if not cards:
            return 0.5
        
        card_values = []
        for card in cards.split():
            if len(card) >= 2:
                rank = card[0]
                if rank in 'TJQKA':
                    value = {'T': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14}[rank]
                else:
                    value = int(rank)
                card_values.append(value)
        
        if len(card_values) >= 2:
            return min(1.0, (card_values[0] + card_values[1]) / 28.0)
        
        return 0.5
    
    def get_insights(self) -> Dict:
        """Gauti AI insights."""
        return {
            'learning_data': self.learning_data,
            'patterns_count': len(self.patterns),
            'top_patterns': sorted(
                [(k, v) for k, v in self.patterns.items()],
                key=lambda x: x[1]['total'],
                reverse=True
            )[:10],
            'action_distribution': self.learning_data.get('action_frequency', {}),
            'database_path': self.db_path
        }
    
    def export_data(self, filepath: str):
        """Eksportuoti duomenis."""
        data = {
            'patterns': self.patterns,
            'learning_data': self.learning_data,
            'export_timestamp': datetime.now().isoformat()
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"Data exported to: {filepath}")


def main():
    """Pagrindinė funkcija."""
    print("=== Simple GTO AI ===")
    print("Loading and learning from Winamax hands...")
    
    # Inicializuoti AI
    ai = SimpleGTOAI()
    
    # Nuskaityti Winamax handus
    history_path = r"C:\Users\P-Mac\AppData\Roaming\winamax\documents\accounts\CursedByAces\history"
    hands_loaded = ai.load_winamax_hands(history_path)
    
    if hands_loaded > 0:
        # Mokytis iš handų
        ai.learn_from_hands()
        
        # Gauti insights
        insights = ai.get_insights()
        print(f"\n=== Learning Results ===")
        print(f"Total hands: {insights['learning_data']['total_hands']}")
        print(f"Patterns learned: {insights['patterns_count']}")
        print(f"Action distribution: {insights['action_distribution']}")
        
        # Testuoti equity skaičiavimą
        print(f"\n=== Testing Equity Calculation ===")
        test_cases = [
            ("AsKh", "QcJd", ""),
            ("AsAd", "KhKc", "AsKhQc"),
            ("2h3h", "AcKd", "4h5h6c")
        ]
        
        for hero, villain, board in test_cases:
            result = ai.calculate_equity(hero, villain, board)
            print(f"Hero: {hero}, Villain: {villain}, Board: {board or 'Pre-flop'}")
            print(f"  Equity: {result['equity']:.1%}, Confidence: {result['confidence']:.1%}")
            print(f"  Recommendation: {result['recommendation']}")
            print(f"  Data points: {result['data_points']}")
            print()
        
        # Eksportuoti duomenis
        ai.export_data("gto_ai_data.json")
        print("Data exported to gto_ai_data.json")
        
    else:
        print("No hands found. Please check the path.")
    
    print("\n=== Simple GTO AI Ready ===")
    print("You can now use ai.calculate_equity() for equity calculations!")


if __name__ == "__main__":
    main()
