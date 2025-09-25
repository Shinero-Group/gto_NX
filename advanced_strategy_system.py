#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pažangus Strategijų Sistema
GTO, Exploitative ir Adaptive strategijos
"""

import random
import json
import sqlite3
import os
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np

class StrategyType(Enum):
    GTO = "gto"
    EXPLOITATIVE = "exploitative"
    ADAPTIVE = "adaptive"

@dataclass
class HandRange:
    """Rankų diapazono reprezentacija"""
    hands: List[str]
    frequency: float
    position: str

class GTOStrategy:
    """Game Theory Optimal strategija"""
    
    def __init__(self):
        self.ranges = self._load_gto_ranges()
        self.solver_data = self._load_solver_data()
    
    def _load_gto_ranges(self) -> Dict:
        """Krauna GTO rankų diapazonus"""
        return {
            'preflop': {
                'early': ['AA', 'KK', 'QQ', 'JJ', 'TT', '99', '88', '77', '66', '55', '44', '33', '22',
                         'AKs', 'AQs', 'AJs', 'ATs', 'A9s', 'A8s', 'A7s', 'A6s', 'A5s', 'A4s', 'A3s', 'A2s',
                         'AKo', 'AQo', 'AJo', 'ATo', 'A9o', 'A8o', 'A7o', 'A6o', 'A5o', 'A4o', 'A3o', 'A2o',
                         'KQs', 'KJs', 'KTs', 'K9s', 'K8s', 'K7s', 'K6s', 'K5s', 'K4s', 'K3s', 'K2s',
                         'KQo', 'KJo', 'KTo', 'K9o', 'K8o', 'K7o', 'K6o', 'K5o', 'K4o', 'K3o', 'K2o',
                         'QJs', 'QTs', 'Q9s', 'Q8s', 'Q7s', 'Q6s', 'Q5s', 'Q4s', 'Q3s', 'Q2s',
                         'QJo', 'QTo', 'Q9o', 'Q8o', 'Q7o', 'Q6o', 'Q5o', 'Q4o', 'Q3o', 'Q2o',
                         'JTs', 'J9s', 'J8s', 'J7s', 'J6s', 'J5s', 'J4s', 'J3s', 'J2s',
                         'JTo', 'J9o', 'J8o', 'J7o', 'J6o', 'J5o', 'J4o', 'J3o', 'J2o',
                         'T9s', 'T8s', 'T7s', 'T6s', 'T5s', 'T4s', 'T3s', 'T2s',
                         'T9o', 'T8o', 'T7o', 'T6o', 'T5o', 'T4o', 'T3o', 'T2o',
                         '98s', '97s', '96s', '95s', '94s', '93s', '92s',
                         '98o', '97o', '96o', '95o', '94o', '93o', '92o',
                         '87s', '86s', '85s', '84s', '83s', '82s',
                         '87o', '86o', '85o', '84o', '83o', '82o',
                         '76s', '75s', '74s', '73s', '72s',
                         '76o', '75o', '74o', '73o', '72o',
                         '65s', '64s', '63s', '62s',
                         '65o', '64o', '63o', '62o',
                         '54s', '53s', '52s',
                         '54o', '53o', '52o',
                         '43s', '42s',
                         '43o', '42o',
                         '32s', '32o'],
                'middle': ['AA', 'KK', 'QQ', 'JJ', 'TT', '99', '88', '77', '66', '55', '44', '33', '22',
                          'AKs', 'AQs', 'AJs', 'ATs', 'A9s', 'A8s', 'A7s', 'A6s', 'A5s', 'A4s', 'A3s', 'A2s',
                          'AKo', 'AQo', 'AJo', 'ATo', 'A9o', 'A8o', 'A7o', 'A6o', 'A5o', 'A4o', 'A3o', 'A2o',
                          'KQs', 'KJs', 'KTs', 'K9s', 'K8s', 'K7s', 'K6s', 'K5s', 'K4s', 'K3s', 'K2s',
                          'KQo', 'KJo', 'KTo', 'K9o', 'K8o', 'K7o', 'K6o', 'K5o', 'K4o', 'K3o', 'K2o',
                          'QJs', 'QTs', 'Q9s', 'Q8s', 'Q7s', 'Q6s', 'Q5s', 'Q4s', 'Q3s', 'Q2s',
                          'QJo', 'QTo', 'Q9o', 'Q8o', 'Q7o', 'Q6o', 'Q5o', 'Q4o', 'Q3o', 'Q2o',
                          'JTs', 'J9s', 'J8s', 'J7s', 'J6s', 'J5s', 'J4s', 'J3s', 'J2s',
                          'JTo', 'J9o', 'J8o', 'J7o', 'J6o', 'J5o', 'J4o', 'J3o', 'J2o',
                          'T9s', 'T8s', 'T7s', 'T6s', 'T5s', 'T4s', 'T3s', 'T2s',
                          'T9o', 'T8o', 'T7o', 'T6o', 'T5o', 'T4o', 'T3o', 'T2o',
                          '98s', '97s', '96s', '95s', '94s', '93s', '92s',
                          '98o', '97o', '96o', '95o', '94o', '93o', '92o',
                          '87s', '86s', '85s', '84s', '83s', '82s',
                          '87o', '86o', '85o', '84o', '83o', '82o',
                          '76s', '75s', '74s', '73s', '72s',
                          '76o', '75o', '74o', '73o', '72o',
                          '65s', '64s', '63s', '62s',
                          '65o', '64o', '63o', '62o',
                          '54s', '53s', '52s',
                          '54o', '53o', '52o',
                          '43s', '42s',
                          '43o', '42o',
                          '32s', '32o'],
                'late': ['AA', 'KK', 'QQ', 'JJ', 'TT', '99', '88', '77', '66', '55', '44', '33', '22',
                        'AKs', 'AQs', 'AJs', 'ATs', 'A9s', 'A8s', 'A7s', 'A6s', 'A5s', 'A4s', 'A3s', 'A2s',
                        'AKo', 'AQo', 'AJo', 'ATo', 'A9o', 'A8o', 'A7o', 'A6o', 'A5o', 'A4o', 'A3o', 'A2o',
                        'KQs', 'KJs', 'KTs', 'K9s', 'K8s', 'K7s', 'K6s', 'K5s', 'K4s', 'K3s', 'K2s',
                        'KQo', 'KJo', 'KTo', 'K9o', 'K8o', 'K7o', 'K6o', 'K5o', 'K4o', 'K3o', 'K2o',
                        'QJs', 'QTs', 'Q9s', 'Q8s', 'Q7s', 'Q6s', 'Q5s', 'Q4s', 'Q3s', 'Q2s',
                        'QJo', 'QTo', 'Q9o', 'Q8o', 'Q7o', 'Q6o', 'Q5o', 'Q4o', 'Q3o', 'Q2o',
                        'JTs', 'J9s', 'J8s', 'J7s', 'J6s', 'J5s', 'J4s', 'J3s', 'J2s',
                        'JTo', 'J9o', 'J8o', 'J7o', 'J6o', 'J5o', 'J4o', 'J3o', 'J2o',
                        'T9s', 'T8s', 'T7s', 'T6s', 'T5s', 'T4s', 'T3s', 'T2s',
                        'T9o', 'T8o', 'T7o', 'T6o', 'T5o', 'T4o', 'T3o', 'T2o',
                        '98s', '97s', '96s', '95s', '94s', '93s', '92s',
                        '98o', '97o', '96o', '95o', '94o', '93o', '92o',
                        '87s', '86s', '85s', '84s', '83s', '82s',
                        '87o', '86o', '85o', '84o', '83o', '82o',
                        '76s', '75s', '74s', '73s', '72s',
                        '76o', '75o', '74o', '73o', '72o',
                        '65s', '64s', '63s', '62s',
                        '65o', '64o', '63o', '62o',
                        '54s', '53s', '52s',
                        '54o', '53o', '52o',
                        '43s', '42s',
                        '43o', '42o',
                        '32s', '32o'],
                'blinds': ['AA', 'KK', 'QQ', 'JJ', 'TT', '99', '88', '77', '66', '55', '44', '33', '22',
                          'AKs', 'AQs', 'AJs', 'ATs', 'A9s', 'A8s', 'A7s', 'A6s', 'A5s', 'A4s', 'A3s', 'A2s',
                          'AKo', 'AQo', 'AJo', 'ATo', 'A9o', 'A8o', 'A7o', 'A6o', 'A5o', 'A4o', 'A3o', 'A2o',
                          'KQs', 'KJs', 'KTs', 'K9s', 'K8s', 'K7s', 'K6s', 'K5s', 'K4s', 'K3s', 'K2s',
                          'KQo', 'KJo', 'KTo', 'K9o', 'K8o', 'K7o', 'K6o', 'K5o', 'K4o', 'K3o', 'K2o',
                          'QJs', 'QTs', 'Q9s', 'Q8s', 'Q7s', 'Q6s', 'Q5s', 'Q4s', 'Q3s', 'Q2s',
                          'QJo', 'QTo', 'Q9o', 'Q8o', 'Q7o', 'Q6o', 'Q5o', 'Q4o', 'Q3o', 'Q2o',
                          'JTs', 'J9s', 'J8s', 'J7s', 'J6s', 'J5s', 'J4s', 'J3s', 'J2s',
                          'JTo', 'J9o', 'J8o', 'J7o', 'J6o', 'J5o', 'J4o', 'J3o', 'J2o',
                          'T9s', 'T8s', 'T7s', 'T6s', 'T5s', 'T4s', 'T3s', 'T2s',
                          'T9o', 'T8o', 'T7o', 'T6o', 'T5o', 'T4o', 'T3o', 'T2o',
                          '98s', '97s', '96s', '95s', '94s', '93s', '92s',
                          '98o', '97o', '96o', '95o', '94o', '93o', '92o',
                          '87s', '86s', '85s', '84s', '83s', '82s',
                          '87o', '86o', '85o', '84o', '83o', '82o',
                          '76s', '75s', '74s', '73s', '72s',
                          '76o', '75o', '74o', '73o', '72o',
                          '65s', '64s', '63s', '62s',
                          '65o', '64o', '63o', '62o',
                          '54s', '53s', '52s',
                          '54o', '53o', '52o',
                          '43s', '42s',
                          '43o', '42o',
                          '32s', '32o']
            }
        }
    
    def _load_solver_data(self) -> Dict:
        """Krauna solver duomenis"""
        return {
            'equity_thresholds': {
                'preflop': 0.6,
                'flop': 0.55,
                'turn': 0.5,
                'river': 0.45
            },
            'bet_sizing': {
                'value_bet': 0.75,
                'bluff_bet': 0.5,
                'cbet': 0.67
            }
        }
    
    def get_action(self, hand: str, position: str, pot_size: int, 
                   bet_to_call: int, board: List[str] = None) -> Tuple[str, int]:
        """Gauna GTO veiksmą"""
        
        # Tikrina ar ranka yra range'e
        if hand not in self.ranges['preflop'][position]:
            return "fold", 0
        
        # Skaičiuoja equity
        equity = self._calculate_equity(hand, board or [])
        
        # Nustato veiksmą pagal equity
        if equity > 0.8:
            if bet_to_call == 0:
                return "raise", int(pot_size * 0.75)
            else:
                return "raise", bet_to_call * 2
        elif equity > 0.6:
            if bet_to_call == 0:
                return "raise", int(pot_size * 0.5)
            elif bet_to_call < pot_size * 0.3:
                return "call", bet_to_call
            else:
                return "fold", 0
        elif equity > 0.4:
            if bet_to_call == 0 and position in ['late', 'blinds']:
                return "call", 10
            elif bet_to_call < pot_size * 0.2:
                return "call", bet_to_call
            else:
                return "fold", 0
        else:
            if bet_to_call == 0 and position == 'late':
                return "call", 10
            else:
                return "fold", 0
    
    def _calculate_equity(self, hand: str, board: List[str]) -> float:
        """Skaičiuoja rankos equity"""
        # Paprastas equity skaičiavimas
        if len(board) == 0:  # Preflop
            return self._get_preflop_equity(hand)
        else:
            return self._get_postflop_equity(hand, board)
    
    def _get_preflop_equity(self, hand: str) -> float:
        """Gauna preflop equity"""
        equity_map = {
            'AA': 0.85, 'KK': 0.82, 'QQ': 0.80, 'JJ': 0.78, 'TT': 0.75,
            '99': 0.72, '88': 0.69, '77': 0.66, '66': 0.63, '55': 0.60,
            '44': 0.57, '33': 0.54, '22': 0.51,
            'AKs': 0.67, 'AQs': 0.66, 'AJs': 0.65, 'ATs': 0.64,
            'A9s': 0.63, 'A8s': 0.62, 'A7s': 0.61, 'A6s': 0.60,
            'A5s': 0.59, 'A4s': 0.58, 'A3s': 0.57, 'A2s': 0.56,
            'AKo': 0.65, 'AQo': 0.64, 'AJo': 0.63, 'ATo': 0.62,
            'A9o': 0.61, 'A8o': 0.60, 'A7o': 0.59, 'A6o': 0.58,
            'A5o': 0.57, 'A4o': 0.56, 'A3o': 0.55, 'A2o': 0.54
        }
        
        return equity_map.get(hand, 0.5)
    
    def _get_postflop_equity(self, hand: str, board: List[str]) -> float:
        """Gauna postflop equity"""
        # Paprastas postflop equity skaičiavimas
        base_equity = self._get_preflop_equity(hand)
        
        # Pritaiko pagal lentą
        if len(board) >= 3:  # Flop
            base_equity *= 0.9
        if len(board) >= 4:  # Turn
            base_equity *= 0.95
        if len(board) >= 5:  # River
            base_equity *= 1.0
        
        return min(base_equity, 0.95)

class ExploitativeStrategy:
    """Exploitative strategija"""
    
    def __init__(self):
        self.opponent_profiles = {}
        self.exploitation_data = {}
    
    def update_opponent_profile(self, opponent_name: str, action: str, 
                              bet_size: int, hand_strength: float):
        """Atnaujina priešininko profilį"""
        if opponent_name not in self.opponent_profiles:
            self.opponent_profiles[opponent_name] = {
                'aggression': 0.5,
                'bluff_frequency': 0.1,
                'fold_frequency': 0.3,
                'tightness': 0.5,
                'actions': []
            }
        
        profile = self.opponent_profiles[opponent_name]
        profile['actions'].append({
            'action': action,
            'bet_size': bet_size,
            'hand_strength': hand_strength,
            'timestamp': datetime.now()
        })
        
        # Atnaujina profilio parametrus
        if action == 'raise':
            profile['aggression'] = min(1.0, profile['aggression'] + 0.05)
        elif action == 'fold':
            profile['fold_frequency'] = min(1.0, profile['fold_frequency'] + 0.02)
        
        if hand_strength < 0.5 and action == 'raise':
            profile['bluff_frequency'] = min(1.0, profile['bluff_frequency'] + 0.01)
    
    def get_action(self, hand: str, position: str, pot_size: int,
                  bet_to_call: int, opponents: List[str], 
                  board: List[str] = None) -> Tuple[str, int]:
        """Gauna exploitative veiksmą"""
        
        # Analizuoja priešininkus
        tight_opponents = []
        loose_opponents = []
        aggressive_opponents = []
        
        for opponent in opponents:
            if opponent in self.opponent_profiles:
                profile = self.opponent_profiles[opponent]
                
                if profile['tightness'] > 0.7:
                    tight_opponents.append(opponent)
                elif profile['tightness'] < 0.3:
                    loose_opponents.append(opponent)
                
                if profile['aggression'] > 0.7:
                    aggressive_opponents.append(opponent)
        
        # Pritaiko strategiją pagal priešininkus
        if len(tight_opponents) > len(loose_opponents):
            return self._exploit_tight_opponents(hand, position, pot_size, bet_to_call)
        elif len(aggressive_opponents) > 0:
            return self._exploit_aggressive_opponents(hand, position, pot_size, bet_to_call)
        else:
            return self._exploit_loose_opponents(hand, position, pot_size, bet_to_call)
    
    def _exploit_tight_opponents(self, hand: str, position: str, 
                               pot_size: int, bet_to_call: int) -> Tuple[str, int]:
        """Eksploatuoja tight priešininkus"""
        # Tight priešininkai dažnai foldina, todėl galima daugiau bluffinti
        if position in ['late', 'blinds']:
            if bet_to_call == 0:
                return "raise", int(pot_size * 0.6)
            elif bet_to_call < pot_size * 0.4:
                return "call", bet_to_call
            else:
                return "fold", 0
        else:
            if bet_to_call == 0:
                return "call", 10
            elif bet_to_call < pot_size * 0.3:
                return "call", bet_to_call
            else:
                return "fold", 0
    
    def _exploit_aggressive_opponents(self, hand: str, position: str,
                                    pot_size: int, bet_to_call: int) -> Tuple[str, int]:
        """Eksploatuoja agresyvius priešininkus"""
        # Agresyvūs priešininkai dažnai betina, todėl reikia stiprių rankų
        if self._is_strong_hand(hand):
            if bet_to_call == 0:
                return "raise", int(pot_size * 0.8)
            else:
                return "raise", bet_to_call * 1.5
        else:
            if bet_to_call == 0:
                return "call", 10
            elif bet_to_call < pot_size * 0.2:
                return "call", bet_to_call
            else:
                return "fold", 0
    
    def _exploit_loose_opponents(self, hand: str, position: str,
                               pot_size: int, bet_to_call: int) -> Tuple[str, int]:
        """Eksploatuoja loose priešininkus"""
        # Loose priešininkai dažnai callina, todėl reikia value betinti
        if self._is_strong_hand(hand):
            if bet_to_call == 0:
                return "raise", int(pot_size * 0.7)
            else:
                return "call", bet_to_call
        else:
            return "fold", 0
    
    def _is_strong_hand(self, hand: str) -> bool:
        """Tikrina ar ranka stipri"""
        strong_hands = ['AA', 'KK', 'QQ', 'JJ', 'TT', '99', '88', '77',
                       'AKs', 'AQs', 'AJs', 'ATs', 'A9s', 'A8s', 'A7s', 'A6s',
                       'AKo', 'AQo', 'AJo', 'ATo', 'A9o', 'A8o', 'A7o', 'A6o',
                       'KQs', 'KJs', 'KTs', 'K9s', 'K8s', 'K7s', 'K6s',
                       'KQo', 'KJo', 'KTo', 'K9o', 'K8o', 'K7o', 'K6o',
                       'QJs', 'QTs', 'Q9s', 'Q8s', 'Q7s', 'Q6s',
                       'QJo', 'QTo', 'Q9o', 'Q8o', 'Q7o', 'Q6o',
                       'JTs', 'J9s', 'J8s', 'J7s', 'J6s',
                       'JTo', 'J9o', 'J8o', 'J7o', 'J6o',
                       'T9s', 'T8s', 'T7s', 'T6s',
                       'T9o', 'T8o', 'T7o', 'T6o',
                       '98s', '97s', '96s',
                       '98o', '97o', '96o',
                       '87s', '86s',
                       '87o', '86o',
                       '76s', '76o',
                       '65s', '65o',
                       '54s', '54o',
                       '43s', '43o',
                       '32s', '32o']
        
        return hand in strong_hands

class AdaptiveStrategy:
    """Adaptyvus strategija"""
    
    def __init__(self):
        self.strategy_weights = {
            'gto': 0.4,
            'exploitative': 0.4,
            'random': 0.2
        }
        self.performance_history = []
        self.current_strategy = 'gto'
    
    def update_performance(self, strategy: str, won: bool, profit: float):
        """Atnaujina strategijos veikimą"""
        self.performance_history.append({
            'strategy': strategy,
            'won': won,
            'profit': profit,
            'timestamp': datetime.now()
        })
        
        # Atnaujina svorius pagal veikimą
        if won:
            self.strategy_weights[strategy] = min(1.0, 
                self.strategy_weights[strategy] + 0.01)
        else:
            self.strategy_weights[strategy] = max(0.0,
                self.strategy_weights[strategy] - 0.01)
        
        # Normalizuoja svorius
        total_weight = sum(self.strategy_weights.values())
        for strategy in self.strategy_weights:
            self.strategy_weights[strategy] /= total_weight
    
    def get_action(self, hand: str, position: str, pot_size: int,
                  bet_to_call: int, opponents: List[str],
                  board: List[str] = None) -> Tuple[str, int]:
        """Gauna adaptyvų veiksmą"""
        
        # Pasirenka strategiją pagal svorius
        strategy = self._choose_strategy()
        
        if strategy == 'gto':
            gto = GTOStrategy()
            return gto.get_action(hand, position, pot_size, bet_to_call, board)
        elif strategy == 'exploitative':
            exploitative = ExploitativeStrategy()
            return exploitative.get_action(hand, position, pot_size, bet_to_call, opponents, board)
        else:  # random
            return self._random_action(pot_size, bet_to_call)
    
    def _choose_strategy(self) -> str:
        """Pasirenka strategiją"""
        strategies = list(self.strategy_weights.keys())
        weights = list(self.strategy_weights.values())
        
        return np.random.choice(strategies, p=weights)
    
    def _random_action(self, pot_size: int, bet_to_call: int) -> Tuple[str, int]:
        """Atsitiktinis veiksmas"""
        actions = ['fold', 'call', 'raise']
        action = random.choice(actions)
        
        if action == 'fold':
            return "fold", 0
        elif action == 'call':
            return "call", bet_to_call
        else:  # raise
            return "raise", int(pot_size * 0.5)

class AdvancedStrategySystem:
    """Pažangus strategijų sistema"""
    
    def __init__(self):
        self.gto_strategy = GTOStrategy()
        self.exploitative_strategy = ExploitativeStrategy()
        self.adaptive_strategy = AdaptiveStrategy()
        self.db_path = "data/strategy_system.db"
        self.init_database()
    
    def init_database(self):
        """Sukuria duomenų bazę"""
        os.makedirs("data", exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Strategijų veikimas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS strategy_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                strategy_type TEXT,
                hand TEXT,
                position TEXT,
                action_taken TEXT,
                won BOOLEAN,
                profit REAL,
                pot_size INTEGER
            )
        ''')
        
        # Priešininkų profiliai
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS opponent_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                opponent_name TEXT,
                aggression REAL,
                bluff_frequency REAL,
                fold_frequency REAL,
                tightness REAL,
                last_updated DATETIME
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def get_optimal_action(self, hand: str, position: str, pot_size: int,
                          bet_to_call: int, opponents: List[str],
                          strategy_type: StrategyType = StrategyType.ADAPTIVE,
                          board: List[str] = None) -> Tuple[str, int]:
        """Gauna optimalų veiksmą"""
        
        if strategy_type == StrategyType.GTO:
            return self.gto_strategy.get_action(hand, position, pot_size, bet_to_call, board)
        elif strategy_type == StrategyType.EXPLOITATIVE:
            return self.exploitative_strategy.get_action(hand, position, pot_size, bet_to_call, opponents, board)
        else:  # ADAPTIVE
            return self.adaptive_strategy.get_action(hand, position, pot_size, bet_to_call, opponents, board)
    
    def update_strategy_performance(self, strategy_type: str, hand: str, position: str,
                                  action: str, won: bool, profit: float, pot_size: int):
        """Atnaujina strategijos veikimą"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO strategy_performance (timestamp, strategy_type, hand, position, 
                                            action_taken, won, profit, pot_size)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (datetime.now(), strategy_type, hand, position, action, won, profit, pot_size))
        
        conn.commit()
        conn.close()
        
        # Atnaujina adaptyvų strategiją
        self.adaptive_strategy.update_performance(strategy_type, won, profit)
    
    def get_strategy_statistics(self) -> Dict:
        """Gauna strategijų statistikas"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Strategijų veikimas
        cursor.execute('''
            SELECT strategy_type,
                   COUNT(*) as total_hands,
                   AVG(CASE WHEN won = 1 THEN 1.0 ELSE 0.0 END) as win_rate,
                   AVG(profit) as avg_profit,
                   SUM(profit) as total_profit
            FROM strategy_performance
            GROUP BY strategy_type
        ''')
        
        strategy_stats = cursor.fetchall()
        
        conn.close()
        
        return {
            'strategies': [
                {
                    'type': row[0],
                    'total_hands': row[1],
                    'win_rate': row[2],
                    'avg_profit': row[3],
                    'total_profit': row[4]
                }
                for row in strategy_stats
            ]
        }

def main():
    """Pagrindinė funkcija"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Advanced Strategy System')
    parser.add_argument('--test', action='store_true', help='Testuoja strategijas')
    parser.add_argument('--statistics', action='store_true', help='Rodo statistikas')
    
    args = parser.parse_args()
    
    strategy_system = AdvancedStrategySystem()
    
    if args.test:
        print("Testuoja strategijas...")
        
        # Testuoja GTO strategiją
        gto_action = strategy_system.get_optimal_action(
            "AA", "early", 100, 0, [], StrategyType.GTO
        )
        print(f"GTO su AA early: {gto_action}")
        
        # Testuoja Exploitative strategiją
        exploitative_action = strategy_system.get_optimal_action(
            "KK", "late", 200, 50, ["TightPlayer"], StrategyType.EXPLOITATIVE
        )
        print(f"Exploitative su KK late: {exploitative_action}")
        
        # Testuoja Adaptive strategiją
        adaptive_action = strategy_system.get_optimal_action(
            "QQ", "middle", 150, 25, ["AggressivePlayer"], StrategyType.ADAPTIVE
        )
        print(f"Adaptive su QQ middle: {adaptive_action}")
    
    elif args.statistics:
        stats = strategy_system.get_strategy_statistics()
        print("STRATEGIJŲ STATISTIKOS")
        print("=" * 40)
        
        for strategy in stats['strategies']:
            print(f"{strategy['type']}:")
            print(f"  Rankų skaičius: {strategy['total_hands']}")
            print(f"  Laimėjimų %: {strategy['win_rate']*100:.1f}%")
            print(f"  Vidutinis pelnas: {strategy['avg_profit']:.2f}")
            print(f"  Bendras pelnas: {strategy['total_profit']:.2f}")
            print()
    
    else:
        print("Advanced Strategy System")
        print("Naudojimas:")
        print("  --test       - Testuoja strategijas")
        print("  --statistics - Rodo statistikas")

if __name__ == "__main__":
    main()

