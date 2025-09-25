#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pažangus Multi-Bot Sistema
3 botai žaidžia vienas prieš kitą ir mokosi be klaidų
"""

import random
import json
import os
import time
import sqlite3
import threading
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import numpy as np
from dataclasses import dataclass
from enum import Enum

class BotType(Enum):
    AGGRESSIVE = "aggressive"
    CONSERVATIVE = "conservative"
    ADAPTIVE = "adaptive"

class Position(Enum):
    EARLY = "early"
    MIDDLE = "middle"
    LATE = "late"
    BLINDS = "blinds"

@dataclass
class Card:
    rank: str
    suit: str
    
    def __str__(self):
        return f"{self.rank}{self.suit}"
    
    def get_value(self):
        """Gauna kortos vertę"""
        if self.rank in ['J', 'Q', 'K']:
            return 11
        elif self.rank == 'A':
            return 14
        elif self.rank == 'T':
            return 10
        else:
            return int(self.rank)

@dataclass
class Hand:
    cards: List[Card]
    
    def get_strength(self):
        """Gauna rankos stiprumą (0-100)"""
        if len(self.cards) != 2:
            return 0
        
        card1, card2 = self.cards
        val1, val2 = card1.get_value(), card2.get_value()
        
        # Pora
        if val1 == val2:
            return 80 + val1
        
        # Suited
        suited = card1.suit == card2.suit
        # Connectors
        connected = abs(val1 - val2) <= 1
        
        # A-K, A-Q, A-J, A-T
        if val1 == 14 or val2 == 14:
            other_val = val2 if val1 == 14 else val1
            if other_val >= 10:
                return 75 + other_val
        
        # K-Q, K-J, Q-J
        if val1 >= 11 and val2 >= 11:
            return 70 + max(val1, val2)
        
        # Suited connectors
        if suited and connected:
            return 60 + max(val1, val2)
        
        # High cards
        if val1 >= 10 or val2 >= 10:
            return 50 + max(val1, val2)
        
        # Low cards
        return max(val1, val2) * 2

class AdvancedBot:
    def __init__(self, name: str, bot_type: BotType, starting_chips: int = 1000):
        self.name = name
        self.bot_type = bot_type
        self.chips = starting_chips
        self.position = Position.EARLY
        self.hand_history = []
        self.opponent_stats = {}
        self.learning_data = {
            'hands_played': 0,
            'hands_won': 0,
            'total_winnings': 0,
            'aggression_factor': 0.5,
            'bluff_frequency': 0.1,
            'fold_frequency': 0.3
        }
        self.current_hand = None
        self.last_action = None
        self.bet_size = 0
        
    def update_position(self, position: Position):
        """Atnaujina poziciją"""
        self.position = position
    
    def receive_cards(self, cards: List[Card]):
        """Gauna kortas"""
        self.current_hand = Hand(cards)
        self.bet_size = 0
    
    def get_hand_strength(self) -> float:
        """Gauna rankos stiprumą"""
        if not self.current_hand:
            return 0
        return self.current_hand.get_strength() / 100.0
    
    def calculate_pot_odds(self, pot_size: int, bet_to_call: int) -> float:
        """Skaičiuoja pot odds"""
        if bet_to_call == 0:
            return 1.0
        return pot_size / (pot_size + bet_to_call)
    
    def get_opponent_aggression(self, opponent_name: str) -> float:
        """Gauna priešininko agresyvumą"""
        if opponent_name not in self.opponent_stats:
            return 0.5
        return self.opponent_stats[opponent_name].get('aggression', 0.5)
    
    def update_opponent_stats(self, opponent_name: str, action: str, bet_size: int):
        """Atnaujina priešininko statistikas"""
        if opponent_name not in self.opponent_stats:
            self.opponent_stats[opponent_name] = {
                'aggression': 0.5,
                'bluff_frequency': 0.1,
                'fold_frequency': 0.3,
                'actions': []
            }
        
        self.opponent_stats[opponent_name]['actions'].append({
            'action': action,
            'bet_size': bet_size,
            'timestamp': time.time()
        })
        
        # Atnaujina agresyvumą
        if action in ['raise', 'all_in']:
            self.opponent_stats[opponent_name]['aggression'] = min(1.0, 
                self.opponent_stats[opponent_name]['aggression'] + 0.1)
        elif action == 'fold':
            self.opponent_stats[opponent_name]['fold_frequency'] = min(1.0,
                self.opponent_stats[opponent_name]['fold_frequency'] + 0.05)
    
    def decide_action(self, pot_size: int, bet_to_call: int, min_bet: int, 
                     opponents: List[str], board_cards: List[Card] = None) -> Tuple[str, int]:
        """Nusprendžia kokį veiksmą atlikti"""
        
        hand_strength = self.get_hand_strength()
        pot_odds = self.calculate_pot_odds(pot_size, bet_to_call)
        
        # Pozicijos koeficientas
        position_factor = {
            Position.EARLY: 0.8,
            Position.MIDDLE: 1.0,
            Position.LATE: 1.2,
            Position.BLINDS: 0.9
        }[self.position]
        
        # Bot tipo strategija
        if self.bot_type == BotType.AGGRESSIVE:
            return self._aggressive_strategy(hand_strength, pot_odds, pot_size, 
                                           bet_to_call, min_bet, position_factor)
        elif self.bot_type == BotType.CONSERVATIVE:
            return self._conservative_strategy(hand_strength, pot_odds, pot_size,
                                             bet_to_call, min_bet, position_factor)
        else:  # ADAPTIVE
            return self._adaptive_strategy(hand_strength, pot_odds, pot_size,
                                         bet_to_call, min_bet, position_factor, opponents)
    
    def _aggressive_strategy(self, hand_strength: float, pot_odds: float, 
                           pot_size: int, bet_to_call: int, min_bet: int, 
                           position_factor: float) -> Tuple[str, int]:
        """Agresyvus botas"""
        
        # Labai stiprios rankos
        if hand_strength > 0.8:
            if bet_to_call == 0:
                return "raise", min_bet * 3
            else:
                return "raise", bet_to_call * 2
        
        # Stiprios rankos
        elif hand_strength > 0.6:
            if bet_to_call == 0:
                return "raise", min_bet * 2
            elif pot_odds > 0.3:
                return "call", bet_to_call
            else:
                return "raise", bet_to_call * 1.5
        
        # Vidutinės rankos
        elif hand_strength > 0.4:
            if bet_to_call == 0 and position_factor > 1.0:
                return "raise", min_bet
            elif pot_odds > 0.4:
                return "call", bet_to_call
            else:
                return "fold", 0
        
        # Silpnos rankos
        else:
            if bet_to_call == 0 and position_factor > 1.1:
                return "call", min_bet
            elif pot_odds > 0.6:
                return "call", bet_to_call
            else:
                return "fold", 0
    
    def _conservative_strategy(self, hand_strength: float, pot_odds: float,
                             pot_size: int, bet_to_call: int, min_bet: int,
                             position_factor: float) -> Tuple[str, int]:
        """Konservatyvus botas"""
        
        # Tik labai stiprios rankos
        if hand_strength > 0.85:
            if bet_to_call == 0:
                return "raise", min_bet * 2
            else:
                return "call", bet_to_call
        
        # Stiprios rankos
        elif hand_strength > 0.7:
            if bet_to_call == 0:
                return "raise", min_bet
            elif pot_odds > 0.25:
                return "call", bet_to_call
            else:
                return "fold", 0
        
        # Vidutinės rankos
        elif hand_strength > 0.5:
            if pot_odds > 0.5:
                return "call", bet_to_call
            else:
                return "fold", 0
        
        # Silpnos rankos
        else:
            if pot_odds > 0.8:
                return "call", bet_to_call
            else:
                return "fold", 0
    
    def _adaptive_strategy(self, hand_strength: float, pot_odds: float,
                          pot_size: int, bet_to_call: int, min_bet: int,
                          position_factor: float, opponents: List[str]) -> Tuple[str, int]:
        """Adaptyvus botas - mokosi iš priešininkų"""
        
        # Analizuoja priešininkų elgesį
        opponent_aggression = np.mean([self.get_opponent_aggression(opp) for opp in opponents])
        
        # Pritaiko strategiją pagal priešininkus
        if opponent_aggression > 0.7:  # Agresyvūs priešininkai
            return self._conservative_strategy(hand_strength, pot_odds, pot_size,
                                             bet_to_call, min_bet, position_factor)
        elif opponent_aggression < 0.3:  # Konservatyvūs priešininkai
            return self._aggressive_strategy(hand_strength, pot_odds, pot_size,
                                           bet_to_call, min_bet, position_factor)
        else:  # Vidutinis elgesys
            # Kombinuoja strategijas
            if hand_strength > 0.7:
                return self._aggressive_strategy(hand_strength, pot_odds, pot_size,
                                               bet_to_call, min_bet, position_factor)
            else:
                return self._conservative_strategy(hand_strength, pot_odds, pot_size,
                                                 bet_to_call, min_bet, position_factor)
    
    def execute_action(self, action: str, bet_size: int, pot_size: int):
        """Vykdo veiksmą"""
        self.last_action = action
        self.bet_size = bet_size
        
        if action == "fold":
            return 0
        elif action == "call":
            self.chips -= bet_size
            return bet_size
        elif action == "raise":
            self.chips -= bet_size
            return bet_size
        elif action == "all_in":
            all_in_amount = self.chips
            self.chips = 0
            return all_in_amount
        
        return 0
    
    def update_learning(self, won: bool, pot_won: int):
        """Atnaujina mokymosi duomenis"""
        self.learning_data['hands_played'] += 1
        
        if won:
            self.learning_data['hands_won'] += 1
            self.learning_data['total_winnings'] += pot_won
            self.chips += pot_won
        
        # Atnaujina agresyvumo koeficientą
        if won and self.last_action in ['raise', 'all_in']:
            self.learning_data['aggression_factor'] = min(1.0, 
                self.learning_data['aggression_factor'] + 0.01)
        elif not won and self.last_action in ['raise', 'all_in']:
            self.learning_data['aggression_factor'] = max(0.0,
                self.learning_data['aggression_factor'] - 0.01)
        
        # Atnaujina bluff dažnį
        if won and self.last_action == 'raise' and self.get_hand_strength() < 0.5:
            self.learning_data['bluff_frequency'] = min(1.0,
                self.learning_data['bluff_frequency'] + 0.005)
        elif not won and self.last_action == 'raise' and self.get_hand_strength() < 0.5:
            self.learning_data['bluff_frequency'] = max(0.0,
                self.learning_data['bluff_frequency'] - 0.005)

class MultiBotGame:
    def __init__(self, bot_names: List[str] = None):
        self.bots = []
        self.pot = 0
        self.board = []
        self.deck = self._create_deck()
        self.game_log = []
        self.db_path = "data/multi_bot_games.db"
        self.init_database()
        
        if bot_names is None:
            bot_names = ["AggressiveBot", "ConservativeBot", "AdaptiveBot"]
        
        # Sukuria botus
        bot_types = [BotType.AGGRESSIVE, BotType.CONSERVATIVE, BotType.ADAPTIVE]
        for i, name in enumerate(bot_names):
            bot = AdvancedBot(name, bot_types[i], 1000)
            self.bots.append(bot)
    
    def _create_deck(self) -> List[Card]:
        """Sukuria kaladę"""
        deck = []
        suits = ['♠', '♥', '♦', '♣']
        ranks = ['2', '3', '4', '5', '6', '7', '8', '9', 'T', 'J', 'Q', 'K', 'A']
        
        for suit in suits:
            for rank in ranks:
                deck.append(Card(rank, suit))
        
        random.shuffle(deck)
        return deck
    
    def init_database(self):
        """Sukuria duomenų bazę"""
        os.makedirs("data", exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Žaidimų lentelė
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS games (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                winner TEXT,
                pot_size INTEGER,
                hands_played INTEGER,
                game_duration REAL
            )
        ''')
        
        # Botų statistikos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bot_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                game_id INTEGER,
                bot_name TEXT,
                bot_type TEXT,
                final_chips INTEGER,
                hands_won INTEGER,
                hands_played INTEGER,
                aggression_factor REAL,
                bluff_frequency REAL,
                FOREIGN KEY (game_id) REFERENCES games (id)
            )
        ''')
        
        # Rankų istorija
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hand_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                game_id INTEGER,
                hand_number INTEGER,
                bot_name TEXT,
                action TEXT,
                bet_size INTEGER,
                hand_strength REAL,
                pot_size INTEGER,
                FOREIGN KEY (game_id) REFERENCES games (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def deal_cards(self):
        """Dalina kortas"""
        self.deck = self._create_deck()
        
        for bot in self.bots:
            if bot.chips > 0:
                cards = [self.deck.pop(), self.deck.pop()]
                bot.receive_cards(cards)
    
    def play_hand(self) -> Dict:
        """Žaidžia vieną ranką"""
        active_bots = [bot for bot in self.bots if bot.chips > 0]
        
        if len(active_bots) < 2:
            return None
        
        self.deal_cards()
        self.pot = 0
        self.board = []
        
        # Blinds
        small_blind = 10
        big_blind = 20
        
        # Pirmas botas - small blind
        active_bots[0].execute_action("call", small_blind, self.pot)
        self.pot += small_blind
        
        # Antras botas - big blind
        active_bots[1].execute_action("call", big_blind, self.pot)
        self.pot += big_blind
        
        # Preflop betting
        self._betting_round(active_bots, "preflop")
        
        if len([bot for bot in active_bots if bot.chips > 0]) < 2:
            return self._end_hand(active_bots)
        
        # Flop
        self.board = [self.deck.pop() for _ in range(3)]
        self._betting_round(active_bots, "flop")
        
        if len([bot for bot in active_bots if bot.chips > 0]) < 2:
            return self._end_hand(active_bots)
        
        # Turn
        self.board.append(self.deck.pop())
        self._betting_round(active_bots, "turn")
        
        if len([bot for bot in active_bots if bot.chips > 0]) < 2:
            return self._end_hand(active_bots)
        
        # River
        self.board.append(self.deck.pop())
        self._end_hand(active_bots)
        
        return {
            'pot': self.pot,
            'board': [str(card) for card in self.board],
            'active_bots': len([bot for bot in active_bots if bot.chips > 0])
        }
    
    def _betting_round(self, active_bots: List[AdvancedBot], round_name: str):
        """Betting round"""
        current_bet = 0
        bets_placed = 0
        last_raiser = None
        
        for i, bot in enumerate(active_bots):
            if bot.chips <= 0:
                continue
            
            bet_to_call = current_bet - bot.bet_size
            pot_size = self.pot
            
            # Nusprendžia veiksmą
            action, bet_size = bot.decide_action(
                pot_size, bet_to_call, 20, 
                [b.name for b in active_bots if b != bot], self.board
            )
            
            # Vykdo veiksmą
            actual_bet = bot.execute_action(action, bet_size, pot_size)
            
            if actual_bet > 0:
                self.pot += actual_bet
                current_bet = max(current_bet, actual_bet)
                bets_placed += 1
                
                if action in ['raise', 'all_in']:
                    last_raiser = i
            
            # Logina veiksmą
            self.game_log.append({
                'round': round_name,
                'bot': bot.name,
                'action': action,
                'bet_size': actual_bet,
                'hand_strength': bot.get_hand_strength(),
                'chips': bot.chips
            })
            
            # Atnaujina priešininkų statistikas
            for other_bot in active_bots:
                if other_bot != bot:
                    other_bot.update_opponent_stats(bot.name, action, actual_bet)
    
    def _end_hand(self, active_bots: List[AdvancedBot]) -> Dict:
        """Baigia ranką"""
        remaining_bots = [bot for bot in active_bots if bot.chips > 0]
        
        if len(remaining_bots) == 1:
            winner = remaining_bots[0]
            winner.update_learning(True, self.pot)
            winner.chips += self.pot
            
            for bot in active_bots:
                if bot != winner:
                    bot.update_learning(False, 0)
            
            return {
                'winner': winner.name,
                'pot': self.pot,
                'board': [str(card) for card in self.board]
            }
        
        # Jei keli botai liko, nustato laimėtoją pagal rankos stiprumą
        best_bot = max(remaining_bots, key=lambda b: b.get_hand_strength())
        best_bot.update_learning(True, self.pot)
        best_bot.chips += self.pot
        
        for bot in active_bots:
            if bot != best_bot:
                bot.update_learning(False, 0)
        
        return {
            'winner': best_bot.name,
            'pot': self.pot,
            'board': [str(card) for card in self.board]
        }
    
    def play_game(self, max_hands: int = 100) -> Dict:
        """Žaidžia pilną žaidimą"""
        start_time = time.time()
        hands_played = 0
        
        print(f"\n=== PRADĖTAS MULTI-BOT ŽAIDIMAS ===")
        print(f"Botai: {[bot.name for bot in self.bots]}")
        print(f"Maksimalus rankų skaičius: {max_hands}")
        print("=" * 50)
        
        while hands_played < max_hands:
            active_bots = [bot for bot in self.bots if bot.chips > 0]
            
            if len(active_bots) < 2:
                break
            
        hand_result = self.play_hand()
        if hand_result and 'winner' in hand_result:
            hands_played += 1
            
            print(f"\nRankos #{hands_played}")
            print(f"Laimėtojas: {hand_result['winner']}")
            print(f"Potas: {hand_result['pot']}")
            if 'board' in hand_result:
                print(f"Lenta: {' '.join(hand_result['board'])}")
            
            # Rodo botų chipus
            for bot in self.bots:
                print(f"{bot.name}: {bot.chips} chips")
            
            time.sleep(0.1)  # Trumpa pauzė
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Išsaugo žaidimą į duomenų bazę
        self._save_game(hands_played, duration)
        
        # Rodo galutinius rezultatus
        self._show_final_results(hands_played, duration)
        
        return {
            'hands_played': hands_played,
            'duration': duration,
            'final_chips': {bot.name: bot.chips for bot in self.bots}
        }
    
    def _save_game(self, hands_played: int, duration: float):
        """Išsaugo žaidimą į duomenų bazę"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Išsaugo žaidimą
        cursor.execute('''
            INSERT INTO games (timestamp, winner, pot_size, hands_played, game_duration)
            VALUES (?, ?, ?, ?, ?)
        ''', (datetime.now(), "Multi-Bot Game", self.pot, hands_played, duration))
        
        game_id = cursor.lastrowid
        
        # Išsaugo botų statistikas
        for bot in self.bots:
            cursor.execute('''
                INSERT INTO bot_stats (game_id, bot_name, bot_type, final_chips, 
                                     hands_won, hands_played, aggression_factor, bluff_frequency)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (game_id, bot.name, bot.bot_type.value, bot.chips,
                  bot.learning_data['hands_won'], bot.learning_data['hands_played'],
                  bot.learning_data['aggression_factor'], bot.learning_data['bluff_frequency']))
        
        # Išsaugo rankų istoriją
        for i, log_entry in enumerate(self.game_log):
            cursor.execute('''
                INSERT INTO hand_history (game_id, hand_number, bot_name, action, 
                                        bet_size, hand_strength, pot_size)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (game_id, i // len(self.bots) + 1, log_entry['bot'], log_entry['action'],
                  log_entry['bet_size'], log_entry['hand_strength'], self.pot))
        
        conn.commit()
        conn.close()
    
    def _show_final_results(self, hands_played: int, duration: float):
        """Rodo galutinius rezultatus"""
        print(f"\n" + "=" * 60)
        print("GALUTINIAI REZULTATAI")
        print("=" * 60)
        print(f"Rankų skaičius: {hands_played}")
        print(f"Žaidimo trukmė: {duration:.2f} sekundžių")
        print(f"Vidutinis laikas per ranką: {duration/hands_played:.2f} sekundžių")
        print()
        
        # Rūšiuoja botus pagal chipus
        sorted_bots = sorted(self.bots, key=lambda b: b.chips, reverse=True)
        
        for i, bot in enumerate(sorted_bots):
            win_rate = (bot.learning_data['hands_won'] / 
                       max(1, bot.learning_data['hands_played'])) * 100
            
            print(f"{i+1}. {bot.name} ({bot.bot_type.value})")
            print(f"   Chips: {bot.chips}")
            print(f"   Laimėjimų: {bot.learning_data['hands_won']}/{bot.learning_data['hands_played']} ({win_rate:.1f}%)")
            print(f"   Agresyvumas: {bot.learning_data['aggression_factor']:.3f}")
            print(f"   Bluff dažnis: {bot.learning_data['bluff_frequency']:.3f}")
            print()
    
    def get_statistics(self) -> Dict:
        """Gauna statistikas"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Gauna bendras statistikas
        cursor.execute('''
            SELECT COUNT(*) as total_games, 
                   AVG(hands_played) as avg_hands,
                   AVG(game_duration) as avg_duration
            FROM games
        ''')
        
        stats = cursor.fetchone()
        
        # Gauna botų statistikas
        cursor.execute('''
            SELECT bot_name, bot_type,
                   AVG(final_chips) as avg_chips,
                   AVG(hands_won * 1.0 / hands_played) as win_rate,
                   AVG(aggression_factor) as avg_aggression,
                   AVG(bluff_frequency) as avg_bluff
            FROM bot_stats
            GROUP BY bot_name, bot_type
        ''')
        
        bot_stats = cursor.fetchall()
        
        conn.close()
        
        return {
            'total_games': stats[0] or 0,
            'avg_hands': stats[1] or 0,
            'avg_duration': stats[2] or 0,
            'bot_stats': [
                {
                    'name': row[0],
                    'type': row[1],
                    'avg_chips': row[2],
                    'win_rate': row[3],
                    'aggression': row[4],
                    'bluff_frequency': row[5]
                }
                for row in bot_stats
            ]
        }

def main():
    """Pagrindinė funkcija"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Multi-Bot Poker System')
    parser.add_argument('--hands', type=int, default=50, help='Rankų skaičius')
    parser.add_argument('--bots', nargs='+', default=None, help='Botų vardai')
    parser.add_argument('--statistics', action='store_true', help='Rodyti statistikas')
    
    args = parser.parse_args()
    
    if args.statistics:
        game = MultiBotGame()
        stats = game.get_statistics()
        
        print("MULTI-BOT STATISTIKOS")
        print("=" * 50)
        print(f"Iš viso žaidimų: {stats['total_games']}")
        print(f"Vidutinis rankų skaičius: {stats['avg_hands']:.1f}")
        print(f"Vidutinis laikas: {stats['avg_duration']:.2f} sekundžių")
        print()
        
        for bot_stat in stats['bot_stats']:
            print(f"{bot_stat['name']} ({bot_stat['type']})")
            print(f"  Vidutinis chips: {bot_stat['avg_chips']:.0f}")
            print(f"  Laimėjimų %: {bot_stat['win_rate']*100:.1f}%")
            print(f"  Agresyvumas: {bot_stat['aggression']:.3f}")
            print(f"  Bluff dažnis: {bot_stat['bluff_frequency']:.3f}")
            print()
    else:
        game = MultiBotGame(args.bots)
        game.play_game(args.hands)

if __name__ == "__main__":
    main()

