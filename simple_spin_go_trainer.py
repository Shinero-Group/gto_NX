#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Paprastas Spin & Go Treniruotės Simulatorius
Sukurtas paprastam treniruotės naudojimui su statistikomis
"""

import random
import json
import os
import time
from datetime import datetime
from typing import Dict, List, Tuple
import sqlite3

class SpinGoTrainer:
    def __init__(self):
        self.db_path = "data/training_sessions.db"
        self.init_database()
        
        # Spin & Go variantai (tikri PokerStars variantai)
        self.spin_variants = {
            "2x": {"multiplier": 2, "probability": 0.5},
            "3x": {"multiplier": 3, "probability": 0.3},
            "4x": {"multiplier": 4, "probability": 0.15},
            "5x": {"multiplier": 5, "probability": 0.04},
            "6x": {"multiplier": 6, "probability": 0.01}
        }
        
        # Pradinis stack'as
        self.starting_stack = 500
        
        # Rankų vertės (paprasta sistema)
        self.hand_values = {
            "AA": 100, "KK": 95, "QQ": 90, "JJ": 85, "TT": 80,
            "AK": 78, "AQ": 75, "AJ": 72, "AT": 70,
            "KQ": 68, "KJ": 65, "KT": 62,
            "QJ": 60, "QT": 58, "JT": 55,
            "99": 50, "88": 45, "77": 40, "66": 35, "55": 30,
            "44": 25, "33": 20, "22": 15
        }
    
    def init_database(self):
        """Sukuria duomenų bazę statistikoms"""
        os.makedirs("data", exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Treniruotės sesijos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS training_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_name TEXT NOT NULL,
                start_time DATETIME,
                end_time DATETIME,
                total_games INTEGER DEFAULT 0,
                total_wins INTEGER DEFAULT 0,
                total_profit REAL DEFAULT 0,
                best_multiplier INTEGER DEFAULT 0,
                average_hands_per_game REAL DEFAULT 0
            )
        ''')
        
        # Individualūs žaidimai
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS games (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER,
                game_number INTEGER,
                multiplier INTEGER,
                hands_played INTEGER,
                final_position INTEGER,
                profit REAL,
                hand_history TEXT,
                timestamp DATETIME,
                FOREIGN KEY (session_id) REFERENCES training_sessions (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def get_random_hand(self) -> str:
        """Gauna atsitiktinę ranką"""
        hands = list(self.hand_values.keys())
        return random.choice(hands)
    
    def get_hand_value(self, hand: str) -> int:
        """Gauna rankos vertę"""
        return self.hand_values.get(hand, 0)
    
    def get_spin_multiplier(self) -> int:
        """Gauna Spin & Go multiplikatorių"""
        rand = random.random()
        cumulative = 0
        
        for variant, data in self.spin_variants.items():
            cumulative += data["probability"]
            if rand <= cumulative:
                return data["multiplier"]
        
        return 2  # fallback
    
    def simulate_hand(self, hand: str, position: int, stack: int, blinds: int) -> Dict:
        """Simuliuoja vieną ranką"""
        hand_value = self.get_hand_value(hand)
        
        # Paprasta AI logika
        if hand_value >= 80:  # Labai geros rankos
            action = "all_in" if stack < blinds * 10 else "raise"
        elif hand_value >= 60:  # Geros rankos
            action = "call" if random.random() > 0.3 else "fold"
        elif hand_value >= 40:  # Vidutinės rankos
            action = "call" if random.random() > 0.6 else "fold"
        else:  # Blogos rankos
            action = "fold" if random.random() > 0.1 else "call"
        
        # Rezultato simulavimas
        win_probability = hand_value / 100
        won = random.random() < win_probability
        
        return {
            "hand": hand,
            "action": action,
            "won": won,
            "hand_value": hand_value
        }
    
    def simulate_game(self, player_name: str) -> Dict:
        """Simuliuoja vieną Spin & Go žaidimą"""
        multiplier = self.get_spin_multiplier()
        stack = self.starting_stack
        blinds = 10
        hands_played = 0
        hand_history = []
        
        print(f"\nPradetas Spin & Go zaidimas - Multiplikatorius: {multiplier}x")
        print(f"Pradinis stack'as: {stack}")
        print("-" * 50)
        
        # Simuliuojame rankas iki finalo
        while stack > 0 and stack < 1500:  # 3 žaidėjai
            hand = self.get_random_hand()
            hands_played += 1
            
            hand_result = self.simulate_hand(hand, 1, stack, blinds)
            hand_history.append(hand_result)
            
            print(f"Rankos #{hands_played}: {hand} ({hand_result['hand_value']}/100)")
            print(f"  Veiksmas: {hand_result['action']}")
            
            if hand_result['won']:
                stack += blinds * 2
                print(f"  Laimejote! Stack'as: {stack}")
            else:
                stack -= blinds
                print(f"  Pralaimejote! Stack'as: {stack}")
            
            time.sleep(0.5)  # Realistiškas tempas
        
        # Nustatome poziciją
        if stack >= 1000:
            position = 1  # 1 vieta
            profit = 1.5 * multiplier  # 1.5x buy-in
        elif stack >= 500:
            position = 2  # 2 vieta
            profit = 0.5 * multiplier  # 0.5x buy-in
        else:
            position = 3  # 3 vieta
            profit = 0
        
        print(f"\nZaidimas baigtas!")
        print(f"Pozicija: {position}")
        print(f"Pelnas: {profit:.2f}x")
        print(f"Ranku skaicius: {hands_played}")
        
        return {
            "multiplier": multiplier,
            "hands_played": hands_played,
            "position": position,
            "profit": profit,
            "hand_history": hand_history
        }
    
    def start_training_session(self, player_name: str, games_count: int = 10):
        """Pradeda treniruotes sesija"""
        print(f"\nPradeta treniruotes sesija: {player_name}")
        print(f"Zaidimu skaicius: {games_count}")
        print("=" * 60)
        
        # Duomenų bazės sesija su timeout
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO training_sessions (player_name, start_time)
            VALUES (?, ?)
        ''', (player_name, datetime.now()))
        
        session_id = cursor.lastrowid
        
        total_wins = 0
        total_profit = 0
        best_multiplier = 0
        total_hands = 0
        
        for game_num in range(1, games_count + 1):
            print(f"\nZAIDIMAS #{game_num}/{games_count}")
            print("=" * 40)
            
            game_result = self.simulate_game(player_name)
            
            # Issaugojame zaidima
            cursor.execute('''
                INSERT INTO games (session_id, game_number, multiplier, hands_played, 
                                 final_position, profit, hand_history, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (session_id, game_num, game_result['multiplier'], 
                  game_result['hands_played'], game_result['position'], 
                  game_result['profit'], json.dumps(game_result['hand_history']),
                  datetime.now()))
            
            # Atnaujiname statistikas
            if game_result['position'] <= 2:
                total_wins += 1
            
            total_profit += game_result['profit']
            best_multiplier = max(best_multiplier, game_result['multiplier'])
            total_hands += game_result['hands_played']
            
            # Tarpinis rezultatas
            win_rate = (total_wins / game_num) * 100
            avg_profit = total_profit / game_num
            
            print(f"\nTARPINIS REZULTATAS:")
            print(f"   Laimejimu: {total_wins}/{game_num} ({win_rate:.1f}%)")
            print(f"   Vidutinis pelnas: {avg_profit:.2f}x")
            print(f"   Geriausias multiplikatorius: {best_multiplier}x")
            
            if game_num < games_count:
                input("\nPaspauskite Enter testi...")
        
        # Baigiame sesiją
        end_time = datetime.now()
        avg_hands = total_hands / games_count
        
        cursor.execute('''
            UPDATE training_sessions 
            SET end_time = ?, total_games = ?, total_wins = ?, total_profit = ?,
                best_multiplier = ?, average_hands_per_game = ?
            WHERE id = ?
        ''', (end_time, games_count, total_wins, total_profit, 
              best_multiplier, avg_hands, session_id))
        
        conn.commit()
        conn.close()
        
        # Galutinis rezultatas
        self.show_final_results(player_name, total_wins, games_count, 
                               total_profit, best_multiplier, avg_hands)
    
    def show_final_results(self, player_name: str, wins: int, games: int, 
                          profit: float, best_mult: int, avg_hands: float):
        """Rodo galutinius rezultatus"""
        win_rate = (wins / games) * 100
        avg_profit = profit / games
        
        print("\n" + "=" * 60)
        print("GALUTINIAI REZULTATAI")
        print("=" * 60)
        print(f"Zaidejas: {player_name}")
        print(f"Zaidimu skaicius: {games}")
        print(f"Laimejimu: {wins} ({win_rate:.1f}%)")
        print(f"Bendras pelnas: {profit:.2f}x")
        print(f"Vidutinis pelnas: {avg_profit:.2f}x per zaidima")
        print(f"Geriausias multiplikatorius: {best_mult}x")
        print(f"Vidutinis ranku skaicius: {avg_hands:.1f}")
        
        # Ivertinimas
        if win_rate >= 70:
            rating = "PROFESIONALAS"
        elif win_rate >= 50:
            rating = "PATYRES"
        elif win_rate >= 30:
            rating = "TOBULEJANTIS"
        else:
            rating = "MOKYMASIS"
        
        print(f"\nIVERTINIMAS: {rating}")
        print("=" * 60)
    
    def show_statistics(self, player_name: str = None):
        """Rodo statistikas"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if player_name:
            cursor.execute('''
                SELECT * FROM training_sessions 
                WHERE player_name = ? 
                ORDER BY start_time DESC
            ''', (player_name,))
        else:
            cursor.execute('''
                SELECT * FROM training_sessions 
                ORDER BY start_time DESC
            ''')
        
        sessions = cursor.fetchall()
        
        if not sessions:
            print("NERASTA JOKIU TRENIRUOTES SESIJU")
            return
        
        print("\nTRENIRUOTES STATISTIKOS")
        print("=" * 80)
        
        for session in sessions:
            session_id, name, start, end, games, wins, profit, best_mult, avg_hands = session
            
            win_rate = (wins / games) * 100 if games > 0 else 0
            avg_profit = profit / games if games > 0 else 0
            
            print(f"\nZaidejas: {name}")
            print(f"   Data: {start}")
            print(f"   Zaidimai: {games}")
            print(f"   Laimejimai: {wins} ({win_rate:.1f}%)")
            print(f"   Pelnas: {profit:.2f}x")
            print(f"   Geriausias mult: {best_mult}x")
            print(f"   Vid. rankos: {avg_hands:.1f}")
        
        conn.close()

def main():
    """Pagrindinė funkcija"""
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Spin & Go Treniruotės Simulatorius')
    parser.add_argument('--player', help='Žaidėjo vardas')
    parser.add_argument('--games', type=int, help='Žaidimų skaičius')
    parser.add_argument('--mode', choices=['quick', 'normal', 'intensive'], 
                       default='normal', help='Treniruotės režimas')
    parser.add_argument('--statistics', action='store_true', 
                       help='Peržiūrėti statistikas')
    parser.add_argument('--interactive', action='store_true', 
                       help='Interaktyvus režimas')
    
    args = parser.parse_args()
    
    trainer = SpinGoTrainer()
    
    # Jei nurodytas --statistics
    if args.statistics:
        trainer.show_statistics()
        return
    
    # Jei nurodyti argumentai, paleidžiame tiesiogiai
    if args.player and args.games:
        trainer.start_training_session(args.player, args.games)
        return
    
    # Interaktyvus režimas
    if args.interactive or (not args.player and not args.games):
        while True:
            print("\n" + "=" * 60)
            print("🎰 SPIN & GO TRENIRUOTĖS SIMULIATORIUS")
            print("=" * 60)
            print("1. 🎮 Pradėti treniruotę")
            print("2. 📊 Peržiūrėti statistikas")
            print("3. 🏆 Geriausi rezultatai")
            print("4. ❌ Išeiti")
            print("=" * 60)
            
            choice = input("Pasirinkite (1-4): ").strip()
            
            if choice == "1":
                player_name = input("\n👤 Įveskite savo vardą: ").strip()
                if not player_name:
                    player_name = "Anonimas"
                
                try:
                    games_count = int(input("🎮 Kiek žaidimų žaisti? (1-50): "))
                    games_count = max(1, min(50, games_count))
                except ValueError:
                    games_count = 10
                
                trainer.start_training_session(player_name, games_count)
                
            elif choice == "2":
                player_name = input("\n👤 Įveskite vardą (tuščia = visi): ").strip()
                if not player_name:
                    player_name = None
                
                trainer.show_statistics(player_name)
                
            elif choice == "3":
                print("\n🏆 Geriausi rezultatai bus pridėti ateityje!")
                
            elif choice == "4":
                print("\n👋 Ačiū už treniruotę!")
                break
                
            else:
                print("\n❌ Neteisingas pasirinkimas!")

if __name__ == "__main__":
    main()
