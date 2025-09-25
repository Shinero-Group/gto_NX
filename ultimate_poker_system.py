#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ultimate Poker System
Sujungia visus komponentus: 3 botai, AI mokymasis, strategijos, turnyrai
"""

import random
import json
import sqlite3
import os
import time
import threading
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np

# Importuojame visus komponentus
from advanced_multi_bot_system import AdvancedBot, BotType, MultiBotGame, Card, Hand
from ai_learning_system import AdvancedAILearningSystem, GameState, Action
from advanced_strategy_system import AdvancedStrategySystem, StrategyType
from tournament_system import TournamentSystem, TournamentType

class UltimatePokerSystem:
    """Ultimate Poker System - sujungia visus komponentus"""
    
    def __init__(self):
        self.multi_bot_system = MultiBotGame()
        self.ai_learning_system = AdvancedAILearningSystem()
        self.strategy_system = AdvancedStrategySystem()
        self.tournament_system = TournamentSystem()
        
        self.db_path = "data/ultimate_system.db"
        self.init_database()
        
        # Sistemos būsena
        self.is_running = False
        self.current_mode = "training"
        self.performance_metrics = {
            'games_played': 0,
            'total_winnings': 0,
            'learning_accuracy': 0.0,
            'strategy_performance': {}
        }
    
    def init_database(self):
        """Sukuria duomenų bazę"""
        os.makedirs("data", exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Sistemos metrikos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                mode TEXT,
                games_played INTEGER,
                total_winnings REAL,
                learning_accuracy REAL,
                strategy_performance TEXT
            )
        ''')
        
        # Botų veikimas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bot_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                bot_name TEXT,
                bot_type TEXT,
                games_won INTEGER,
                total_games INTEGER,
                win_rate REAL,
                avg_profit REAL,
                learning_progress REAL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def start_ultimate_system(self, mode: str = "training", duration_minutes: int = 60):
        """Pradeda ultimate sistemą"""
        self.is_running = True
        self.current_mode = mode
        
        print(f"\n{'='*60}")
        print(f"🚀 ULTIMATE POKER SYSTEM PRADĖTAS")
        print(f"{'='*60}")
        print(f"Režimas: {mode}")
        print(f"Trukmė: {duration_minutes} minučių")
        print(f"Botai: 3 (Aggressive, Conservative, Adaptive)")
        print(f"AI Mokymasis: Įjungtas")
        print(f"Strategijos: GTO + Exploitative + Adaptive")
        print(f"Turnyrai: Palaikomi")
        print(f"{'='*60}\n")
        
        # Pradeda komponentus
        self._start_components()
        
        # Pradeda pagrindinį ciklą
        self._run_main_loop(duration_minutes)
        
        # Baigia sistemą
        self._stop_system()
    
    def _start_components(self):
        """Pradeda visus komponentus"""
        # Pradeda AI mokymąsi
        self.ai_learning_system.start_continuous_learning()
        
        # Sukuria botus su pažangomis strategijomis
        self._create_advanced_bots()
        
        print("✅ Visi komponentai paleisti!")
    
    def _create_advanced_bots(self):
        """Sukuria pažangus botus"""
        # Sukuria 3 botus su skirtingomis strategijomis
        self.bots = []
        
        # Aggressive Bot su GTO strategija
        aggressive_bot = AdvancedBot("AggressiveBot", BotType.AGGRESSIVE, 1000)
        aggressive_bot.strategy_type = StrategyType.GTO
        self.bots.append(aggressive_bot)
        
        # Conservative Bot su Exploitative strategija
        conservative_bot = AdvancedBot("ConservativeBot", BotType.CONSERVATIVE, 1000)
        conservative_bot.strategy_type = StrategyType.EXPLOITATIVE
        self.bots.append(conservative_bot)
        
        # Adaptive Bot su Adaptive strategija
        adaptive_bot = AdvancedBot("AdaptiveBot", BotType.ADAPTIVE, 1000)
        adaptive_bot.strategy_type = StrategyType.ADAPTIVE
        self.bots.append(adaptive_bot)
        
        print("✅ Sukurti 3 pažangūs botai!")
    
    def _run_main_loop(self, duration_minutes: int):
        """Vykdo pagrindinį ciklą"""
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        
        game_count = 0
        
        while self.is_running and time.time() < end_time:
            try:
                # Žaidžia žaidimą
                if self.current_mode == "training":
                    self._play_training_game()
                elif self.current_mode == "tournament":
                    self._play_tournament()
                elif self.current_mode == "mixed":
                    # Atsitiktinai pasirenka režimą
                    mode = random.choice(["training", "tournament"])
                    if mode == "training":
                        self._play_training_game()
                    else:
                        self._play_tournament()
                
                game_count += 1
                self.performance_metrics['games_played'] = game_count
                
                # Atnaujina metrikas kas 10 žaidimų
                if game_count % 10 == 0:
                    self._update_metrics()
                    self._show_progress(game_count, duration_minutes)
                
                # Trumpa pauzė
                time.sleep(0.5)
                
            except Exception as e:
                print(f"❌ Klaida žaidime: {e}")
                continue
        
        print(f"\n✅ Sistemos ciklas baigtas! Iš viso žaidimų: {game_count}")
    
    def _play_training_game(self):
        """Žaidžia treniruotės žaidimą"""
        # Sukuria naują multi-bot žaidimą
        game = MultiBotGame()
        
        # Prideda mūsų botus
        for bot in self.bots:
            game.bots.append(bot)
        
        # Žaidžia 20 rankų
        game.play_game(max_hands=20)
        
        # Atnaujina AI mokymąsi
        self._update_ai_learning()
    
    def _play_tournament(self):
        """Žaidžia turnyrą"""
        # Sukuria turnyrą
        tournament_id = self.tournament_system.create_tournament(
            f"Ultimate Tournament {int(time.time())}",
            TournamentType.SNG,
            10.0,
            3
        )
        
        # Registruoja botus
        for bot in self.bots:
            self.tournament_system.register_player(tournament_id, bot.name, 1000)
        
        # Pradeda turnyrą
        self.tournament_system.start_tournament(tournament_id)
    
    def _update_ai_learning(self):
        """Atnaujina AI mokymąsi"""
        # Simuliuoja mokymosi duomenis iš botų
        for bot in self.bots:
            # Sukuria GameState
            state = GameState(
                hand_strength=random.random(),
                position=random.randint(0, 3),
                pot_size=random.randint(100, 1000),
                bet_to_call=random.randint(0, 200),
                stack_size=bot.chips,
                opponents_count=2,
                board_cards=[],
                round_name=random.choice(['preflop', 'flop', 'turn', 'river'])
            )
            
            # Sukuria Action
            action = Action(
                action_type=random.choice(['fold', 'call', 'raise', 'all_in']),
                bet_size=random.randint(0, 100),
                success=random.choice([True, False]),
                reward=random.uniform(-1.0, 1.0)
            )
            
            # Prideda mokymosi duomenis
            self.ai_learning_system.add_training_data(state, action, None, bot.name)
    
    def _update_metrics(self):
        """Atnaujina sistemos metrikas"""
        # Skaičiuoja bendrą pelną
        total_winnings = sum(bot.chips - 1000 for bot in self.bots)
        self.performance_metrics['total_winnings'] = total_winnings
        
        # Gauna AI mokymosi tikslumą
        ai_stats = self.ai_learning_system.get_learning_statistics()
        self.performance_metrics['learning_accuracy'] = ai_stats.get('success_rate', 0.0)
        
        # Gauna strategijų veikimą
        strategy_stats = self.strategy_system.get_strategy_statistics()
        self.performance_metrics['strategy_performance'] = strategy_stats
        
        # Išsaugo į duomenų bazę
        self._save_metrics()
    
    def _save_metrics(self):
        """Išsaugo metrikas į duomenų bazę"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO system_metrics 
            (timestamp, mode, games_played, total_winnings, learning_accuracy, strategy_performance)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now(),
            self.current_mode,
            self.performance_metrics['games_played'],
            self.performance_metrics['total_winnings'],
            self.performance_metrics['learning_accuracy'],
            json.dumps(self.performance_metrics['strategy_performance'])
        ))
        
        # Išsaugo botų veikimą
        for bot in self.bots:
            win_rate = bot.learning_data['hands_won'] / max(1, bot.learning_data['hands_played'])
            avg_profit = bot.learning_data['total_winnings'] / max(1, bot.learning_data['hands_played'])
            
            cursor.execute('''
                INSERT INTO bot_performance 
                (timestamp, bot_name, bot_type, games_won, total_games, win_rate, avg_profit, learning_progress)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                datetime.now(),
                bot.name,
                bot.bot_type.value,
                bot.learning_data['hands_won'],
                bot.learning_data['hands_played'],
                win_rate,
                avg_profit,
                bot.learning_data['aggression_factor']
            ))
        
        conn.commit()
        conn.close()
    
    def _show_progress(self, game_count: int, duration_minutes: int):
        """Rodo pažangą"""
        elapsed_minutes = (time.time() - (time.time() - (duration_minutes * 60))) / 60
        progress = (elapsed_minutes / duration_minutes) * 100
        
        print(f"\n📊 PAŽANGA - Žaidimas #{game_count}")
        print(f"⏱️  Laikas: {elapsed_minutes:.1f}/{duration_minutes} min ({progress:.1f}%)")
        print(f"💰 Bendras pelnas: {self.performance_metrics['total_winnings']:.2f}")
        print(f"🧠 AI tikslumas: {self.performance_metrics['learning_accuracy']*100:.1f}%")
        
        # Rodo botų statistikas
        for bot in self.bots:
            win_rate = bot.learning_data['hands_won'] / max(1, bot.learning_data['hands_played'])
            print(f"   {bot.name}: {win_rate*100:.1f}% laimėjimų, {bot.chips} chips")
    
    def _stop_system(self):
        """Baigia sistemą"""
        self.is_running = False
        
        # Sustabdo AI mokymąsi
        self.ai_learning_system.stop_continuous_learning()
        
        # Išsaugo modelius
        self.ai_learning_system.save_models()
        
        # Rodo galutinius rezultatus
        self._show_final_results()
    
    def _show_final_results(self):
        """Rodo galutinius rezultatus"""
        print(f"\n{'='*60}")
        print("🏆 ULTIMATE POKER SYSTEM - GALUTINIAI REZULTATAI")
        print(f"{'='*60}")
        
        print(f"🎮 Iš viso žaidimų: {self.performance_metrics['games_played']}")
        print(f"💰 Bendras pelnas: {self.performance_metrics['total_winnings']:.2f}")
        print(f"🧠 AI tikslumas: {self.performance_metrics['learning_accuracy']*100:.1f}%")
        print()
        
        # Rodo botų rezultatus
        print("🤖 BOTŲ REZULTATAI:")
        for bot in self.bots:
            win_rate = bot.learning_data['hands_won'] / max(1, bot.learning_data['hands_played'])
            total_profit = bot.chips - 1000
            
            print(f"   {bot.name} ({bot.bot_type.value}):")
            print(f"     Laimėjimų: {win_rate*100:.1f}%")
            print(f"     Pelnas: {total_profit:.2f}")
            print(f"     Chips: {bot.chips}")
            print(f"     Agresyvumas: {bot.learning_data['aggression_factor']:.3f}")
            print()
        
        # Rodo strategijų veikimą
        strategy_stats = self.performance_metrics['strategy_performance']
        if 'strategies' in strategy_stats:
            print("📈 STRATEGIJŲ VEIKIMAS:")
            for strategy in strategy_stats['strategies']:
                print(f"   {strategy['type']}: {strategy['win_rate']*100:.1f}% laimėjimų")
            print()
        
        print("✅ Sistema sėkmingai baigta!")
        print(f"{'='*60}")
    
    def get_system_statistics(self) -> Dict:
        """Gauna sistemos statistikas"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Bendros statistikos
        cursor.execute('''
            SELECT COUNT(*) as total_games,
                   AVG(total_winnings) as avg_winnings,
                   AVG(learning_accuracy) as avg_accuracy
            FROM system_metrics
        ''')
        
        stats = cursor.fetchone()
        
        # Botų statistikos
        cursor.execute('''
            SELECT bot_name, bot_type,
                   AVG(win_rate) as avg_win_rate,
                   AVG(avg_profit) as avg_profit,
                   COUNT(*) as games_played
            FROM bot_performance
            GROUP BY bot_name, bot_type
        ''')
        
        bot_stats = cursor.fetchall()
        
        conn.close()
        
        return {
            'total_games': stats[0] or 0,
            'avg_winnings': stats[1] or 0,
            'avg_accuracy': stats[2] or 0,
            'bots': [
                {
                    'name': row[0],
                    'type': row[1],
                    'win_rate': row[2],
                    'avg_profit': row[3],
                    'games_played': row[4]
                }
                for row in bot_stats
            ]
        }

def main():
    """Pagrindinė funkcija"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Ultimate Poker System')
    parser.add_argument('--mode', choices=['training', 'tournament', 'mixed'], 
                       default='training', help='Sistemos režimas')
    parser.add_argument('--duration', type=int, default=60, 
                       help='Trukmė minutėmis')
    parser.add_argument('--statistics', action='store_true', 
                       help='Rodo statistikas')
    
    args = parser.parse_args()
    
    system = UltimatePokerSystem()
    
    if args.statistics:
        stats = system.get_system_statistics()
        print("ULTIMATE POKER SYSTEM - STATISTIKOS")
        print("=" * 50)
        print(f"Iš viso žaidimų: {stats['total_games']}")
        print(f"Vidutinis pelnas: {stats['avg_winnings']:.2f}")
        print(f"Vidutinis AI tikslumas: {stats['avg_accuracy']*100:.1f}%")
        print()
        
        for bot in stats['bots']:
            print(f"{bot['name']} ({bot['type']}):")
            print(f"  Laimėjimų %: {bot['win_rate']*100:.1f}%")
            print(f"  Vidutinis pelnas: {bot['avg_profit']:.2f}")
            print(f"  Žaidimų skaičius: {bot['games_played']}")
            print()
    
    else:
        # Pradeda sistemą
        system.start_ultimate_system(args.mode, args.duration)

if __name__ == "__main__":
    main()
