#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Turnyrų Sistema
Sukuria ir valdo pokerio turnyrus su 3 botais
"""

import random
import json
import sqlite3
import os
import time
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import threading

class TournamentType(Enum):
    SNG = "sng"  # Sit & Go
    MTT = "mtt"  # Multi-Table Tournament
    CASH = "cash"  # Cash Game

class TournamentStatus(Enum):
    REGISTRATION = "registration"
    RUNNING = "running"
    FINISHED = "finished"
    CANCELLED = "cancelled"

@dataclass
class TournamentPlayer:
    name: str
    chips: int
    position: int
    eliminated: bool
    finish_position: Optional[int] = None
    prize: float = 0.0

@dataclass
class Tournament:
    id: str
    name: str
    tournament_type: TournamentType
    status: TournamentStatus
    buy_in: float
    prize_pool: float
    players: List[TournamentPlayer]
    max_players: int
    current_level: int
    small_blind: int
    big_blind: int
    ante: int
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    winner: Optional[str] = None

class TournamentSystem:
    """Turnyrų sistema"""
    
    def __init__(self):
        self.db_path = "data/tournaments.db"
        self.active_tournaments = {}
        self.tournament_threads = {}
        self.init_database()
        
        # Blinds struktūra
        self.blinds_structure = {
            'sng': [
                {'level': 1, 'small_blind': 10, 'big_blind': 20, 'ante': 0, 'duration': 5},
                {'level': 2, 'small_blind': 15, 'big_blind': 30, 'ante': 0, 'duration': 5},
                {'level': 3, 'small_blind': 25, 'big_blind': 50, 'ante': 0, 'duration': 5},
                {'level': 4, 'small_blind': 50, 'big_blind': 100, 'ante': 0, 'duration': 5},
                {'level': 5, 'small_blind': 75, 'big_blind': 150, 'ante': 0, 'duration': 5},
                {'level': 6, 'small_blind': 100, 'big_blind': 200, 'ante': 0, 'duration': 5},
                {'level': 7, 'small_blind': 150, 'big_blind': 300, 'ante': 0, 'duration': 5},
                {'level': 8, 'small_blind': 200, 'big_blind': 400, 'ante': 0, 'duration': 5},
                {'level': 9, 'small_blind': 300, 'big_blind': 600, 'ante': 0, 'duration': 5},
                {'level': 10, 'small_blind': 400, 'big_blind': 800, 'ante': 0, 'duration': 5}
            ],
            'mtt': [
                {'level': 1, 'small_blind': 25, 'big_blind': 50, 'ante': 0, 'duration': 10},
                {'level': 2, 'small_blind': 50, 'big_blind': 100, 'ante': 0, 'duration': 10},
                {'level': 3, 'small_blind': 75, 'big_blind': 150, 'ante': 0, 'duration': 10},
                {'level': 4, 'small_blind': 100, 'big_blind': 200, 'ante': 0, 'duration': 10},
                {'level': 5, 'small_blind': 150, 'big_blind': 300, 'ante': 0, 'duration': 10},
                {'level': 6, 'small_blind': 200, 'big_blind': 400, 'ante': 0, 'duration': 10},
                {'level': 7, 'small_blind': 300, 'big_blind': 600, 'ante': 0, 'duration': 10},
                {'level': 8, 'small_blind': 400, 'big_blind': 800, 'ante': 0, 'duration': 10},
                {'level': 9, 'small_blind': 500, 'big_blind': 1000, 'ante': 0, 'duration': 10},
                {'level': 10, 'small_blind': 750, 'big_blind': 1500, 'ante': 0, 'duration': 10}
            ]
        }
    
    def init_database(self):
        """Sukuria duomenų bazę"""
        os.makedirs("data", exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Turnyrų lentelė
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tournaments (
                id TEXT PRIMARY KEY,
                name TEXT,
                tournament_type TEXT,
                status TEXT,
                buy_in REAL,
                prize_pool REAL,
                max_players INTEGER,
                current_level INTEGER,
                small_blind INTEGER,
                big_blind INTEGER,
                ante INTEGER,
                start_time DATETIME,
                end_time DATETIME,
                winner TEXT
            )
        ''')
        
        # Žaidėjų lentelė
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tournament_players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tournament_id TEXT,
                player_name TEXT,
                starting_chips INTEGER,
                final_chips INTEGER,
                position INTEGER,
                finish_position INTEGER,
                prize REAL,
                eliminated BOOLEAN,
                FOREIGN KEY (tournament_id) REFERENCES tournaments (id)
            )
        ''')
        
        # Turnyrų istorija
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tournament_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tournament_id TEXT,
                hand_number INTEGER,
                level INTEGER,
                small_blind INTEGER,
                big_blind INTEGER,
                pot_size INTEGER,
                winner TEXT,
                action_log TEXT,
                FOREIGN KEY (tournament_id) REFERENCES tournaments (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_tournament(self, name: str, tournament_type: TournamentType, 
                         buy_in: float, max_players: int = 3) -> str:
        """Sukuria turnyrą"""
        tournament_id = f"tournament_{int(time.time())}"
        
        tournament = Tournament(
            id=tournament_id,
            name=name,
            tournament_type=tournament_type,
            status=TournamentStatus.REGISTRATION,
            buy_in=buy_in,
            prize_pool=buy_in * max_players,
            players=[],
            max_players=max_players,
            current_level=1,
            small_blind=0,
            big_blind=0,
            ante=0
        )
        
        # Nustato pradinius blinds
        blinds = self.blinds_structure[tournament_type.value][0]
        tournament.small_blind = blinds['small_blind']
        tournament.big_blind = blinds['big_blind']
        tournament.ante = blinds['ante']
        
        self.active_tournaments[tournament_id] = tournament
        
        # Išsaugo į duomenų bazę
        self._save_tournament(tournament)
        
        print(f"Sukurtas turnyras: {name} (ID: {tournament_id})")
        return tournament_id
    
    def register_player(self, tournament_id: str, player_name: str, 
                       starting_chips: int = 1000) -> bool:
        """Registruoja žaidėją į turnyrą"""
        if tournament_id not in self.active_tournaments:
            print(f"Turnyras {tournament_id} nerastas")
            return False
        
        tournament = self.active_tournaments[tournament_id]
        
        if len(tournament.players) >= tournament.max_players:
            print(f"Turnyras {tournament_id} pilnas")
            return False
        
        if tournament.status != TournamentStatus.REGISTRATION:
            print(f"Turnyras {tournament_id} jau prasidėjo")
            return False
        
        player = TournamentPlayer(
            name=player_name,
            chips=starting_chips,
            position=len(tournament.players),
            eliminated=False
        )
        
        tournament.players.append(player)
        
        print(f"Žaidėjas {player_name} užsiregistravo į turnyrą {tournament.name}")
        return True
    
    def start_tournament(self, tournament_id: str) -> bool:
        """Pradeda turnyrą"""
        if tournament_id not in self.active_tournaments:
            print(f"Turnyras {tournament_id} nerastas")
            return False
        
        tournament = self.active_tournaments[tournament_id]
        
        if len(tournament.players) < 2:
            print(f"Turnyras {tournament_id} turi per mažai žaidėjų")
            return False
        
        tournament.status = TournamentStatus.RUNNING
        tournament.start_time = datetime.now()
        
        # Pradeda turnyro thread
        tournament_thread = threading.Thread(
            target=self._run_tournament,
            args=(tournament_id,)
        )
        tournament_thread.daemon = True
        tournament_thread.start()
        
        self.tournament_threads[tournament_id] = tournament_thread
        
        print(f"Turnyras {tournament.name} prasidėjo!")
        return True
    
    def _run_tournament(self, tournament_id: str):
        """Vykdo turnyrą"""
        tournament = self.active_tournaments[tournament_id]
        
        print(f"\n=== TURNYRAS PRASIDĖJO: {tournament.name} ===")
        print(f"Žaidėjai: {[p.name for p in tournament.players]}")
        print(f"Prizo fondas: {tournament.prize_pool}")
        print("=" * 50)
        
        hand_number = 0
        
        while tournament.status == TournamentStatus.RUNNING:
            active_players = [p for p in tournament.players if not p.eliminated]
            
            if len(active_players) <= 1:
                break
            
            hand_number += 1
            
            # Žaidžia ranką
            self._play_tournament_hand(tournament, hand_number)
            
            # Patikrina ar reikia keisti levelį
            self._check_level_change(tournament)
            
            # Trumpa pauzė
            time.sleep(0.1)
        
        # Baigia turnyrą
        self._finish_tournament(tournament)
    
    def _play_tournament_hand(self, tournament: Tournament, hand_number: int):
        """Žaidžia turnyro ranką"""
        active_players = [p for p in tournament.players if not p.eliminated]
        
        if len(active_players) < 2:
            return
        
        # Dalina kortas
        deck = self._create_deck()
        random.shuffle(deck)
        
        # Kiekvienas žaidėjas gauna 2 kortas
        for player in active_players:
            player.cards = [deck.pop(), deck.pop()]
        
        # Blinds
        small_blind_pos = (hand_number - 1) % len(active_players)
        big_blind_pos = (small_blind_pos + 1) % len(active_players)
        
        # Small blind
        small_blind_player = active_players[small_blind_pos]
        small_blind_amount = min(tournament.small_blind, small_blind_player.chips)
        small_blind_player.chips -= small_blind_amount
        
        # Big blind
        big_blind_player = active_players[big_blind_pos]
        big_blind_amount = min(tournament.big_blind, big_blind_player.chips)
        big_blind_player.chips -= big_blind_amount
        
        pot = small_blind_amount + big_blind_amount
        
        # Betting round
        current_bet = tournament.big_blind
        last_raiser = big_blind_pos
        
        for i in range(len(active_players)):
            player_pos = (big_blind_pos + 1 + i) % len(active_players)
            player = active_players[player_pos]
            
            if player.chips <= 0:
                continue
            
            # Nusprendžia veiksmą
            action = self._decide_tournament_action(player, current_bet, pot, tournament)
            
            if action == 'fold':
                player.eliminated = True
                player.finish_position = len(tournament.players) - len([p for p in tournament.players if not p.eliminated]) + 1
            elif action == 'call':
                call_amount = min(current_bet, player.chips)
                player.chips -= call_amount
                pot += call_amount
            elif action == 'raise':
                raise_amount = min(current_bet * 2, player.chips)
                player.chips -= raise_amount
                pot += raise_amount
                current_bet = raise_amount
                last_raiser = player_pos
            elif action == 'all_in':
                all_in_amount = player.chips
                player.chips = 0
                pot += all_in_amount
                if all_in_amount > current_bet:
                    current_bet = all_in_amount
                    last_raiser = player_pos
        
        # Nustato laimėtoją
        remaining_players = [p for p in active_players if not p.eliminated]
        
        if len(remaining_players) == 1:
            winner = remaining_players[0]
            winner.chips += pot
        else:
            # Paprastas laimėtojo nustatymas pagal rankos stiprumą
            winner = self._determine_hand_winner(remaining_players)
            winner.chips += pot
        
        # Išsaugo rankos istoriją
        self._save_hand_history(tournament, hand_number, pot, winner.name if winner else "None")
        
        # Rodo rezultatą
        if hand_number % 10 == 0:  # Rodo kas 10 rankų
            print(f"\nRankos #{hand_number}")
            print(f"Potas: {pot}")
            print(f"Laimėtojas: {winner.name if winner else 'Nėra'}")
            for player in active_players:
                print(f"{player.name}: {player.chips} chips")
    
    def _decide_tournament_action(self, player: TournamentPlayer, current_bet: int, 
                                 pot: int, tournament: Tournament) -> str:
        """Nusprendžia turnyro veiksmą"""
        # Paprastas turnyro veiksmų nustatymas
        hand_strength = self._calculate_hand_strength(player.cards)
        
        # ICM koeficientas (kuo mažiau žaidėjų, tuo konservatyviau)
        active_players = len([p for p in tournament.players if not p.eliminated])
        icm_factor = 1.0 - (active_players - 2) * 0.1  # Mažina agresyvumą
        
        if hand_strength > 0.8 * icm_factor:
            if current_bet == 0:
                return "raise"
            else:
                return "call"
        elif hand_strength > 0.6 * icm_factor:
            if current_bet == 0:
                return "call"
            elif current_bet < pot * 0.3:
                return "call"
            else:
                return "fold"
        elif hand_strength > 0.4 * icm_factor:
            if current_bet == 0:
                return "call"
            else:
                return "fold"
        else:
            if current_bet == 0 and active_players <= 3:
                return "call"  # Bluff paskutinėse pozicijose
            else:
                return "fold"
    
    def _calculate_hand_strength(self, cards: List[str]) -> float:
        """Skaičiuoja rankos stiprumą"""
        if len(cards) != 2:
            return 0.0
        
        # Paprastas rankos stiprumo skaičiavimas
        card1, card2 = cards[0], cards[1]
        
        # Pora
        if card1[0] == card2[0]:
            return 0.8 + (self._get_card_value(card1[0]) / 14.0) * 0.2
        
        # Suited
        suited = card1[1] == card2[1]
        
        # High cards
        val1 = self._get_card_value(card1[0])
        val2 = self._get_card_value(card2[0])
        
        if val1 >= 11 or val2 >= 11:
            return 0.6 + (max(val1, val2) / 14.0) * 0.2
        
        # Low cards
        return (val1 + val2) / 28.0
    
    def _get_card_value(self, rank: str) -> int:
        """Gauna kortos vertę"""
        if rank in ['J', 'Q', 'K']:
            return 11
        elif rank == 'A':
            return 14
        else:
            return int(rank)
    
    def _determine_hand_winner(self, players: List[TournamentPlayer]) -> TournamentPlayer:
        """Nustato rankos laimėtoją"""
        best_player = players[0]
        best_strength = self._calculate_hand_strength(best_player.cards)
        
        for player in players[1:]:
            strength = self._calculate_hand_strength(player.cards)
            if strength > best_strength:
                best_strength = strength
                best_player = player
        
        return best_player
    
    def _check_level_change(self, tournament: Tournament):
        """Tikrina ar reikia keisti levelį"""
        blinds = self.blinds_structure[tournament.tournament_type.value]
        
        if tournament.current_level < len(blinds):
            current_blinds = blinds[tournament.current_level - 1]
            next_blinds = blinds[tournament.current_level]
            
            # Patikrina ar praėjo laikas
            if tournament.start_time:
                elapsed = datetime.now() - tournament.start_time
                level_duration = timedelta(minutes=current_blinds['duration'])
                
                if elapsed >= level_duration * tournament.current_level:
                    tournament.current_level += 1
                    tournament.small_blind = next_blinds['small_blind']
                    tournament.big_blind = next_blinds['big_blind']
                    tournament.ante = next_blinds['ante']
                    
                    print(f"\nLEVEL {tournament.current_level}: {tournament.small_blind}/{tournament.big_blind}")
    
    def _finish_tournament(self, tournament: Tournament):
        """Baigia turnyrą"""
        tournament.status = TournamentStatus.FINISHED
        tournament.end_time = datetime.now()
        
        # Nustato finišo pozicijas
        remaining_players = [p for p in tournament.players if not p.eliminated]
        
        if remaining_players:
            tournament.winner = remaining_players[0].name
            remaining_players[0].finish_position = 1
            remaining_players[0].prize = tournament.prize_pool * 0.6  # 60% pirmam
            
            if len(remaining_players) > 1:
                remaining_players[1].finish_position = 2
                remaining_players[1].prize = tournament.prize_pool * 0.3  # 30% antram
            
            if len(remaining_players) > 2:
                remaining_players[2].finish_position = 3
                remaining_players[2].prize = tournament.prize_pool * 0.1  # 10% trečiam
        
        # Išsaugo turnyrą
        self._save_tournament(tournament)
        
        # Rodo rezultatus
        self._show_tournament_results(tournament)
    
    def _show_tournament_results(self, tournament: Tournament):
        """Rodo turnyro rezultatus"""
        print(f"\n" + "=" * 60)
        print(f"TURNYRAS BAIGTAS: {tournament.name}")
        print("=" * 60)
        print(f"Laikotarpis: {tournament.start_time} - {tournament.end_time}")
        print(f"Laimėtojas: {tournament.winner}")
        print(f"Prizo fondas: {tournament.prize_pool}")
        print()
        
        # Rūšiuoja žaidėjus pagal poziciją
        sorted_players = sorted(tournament.players, key=lambda p: p.finish_position or 999)
        
        for i, player in enumerate(sorted_players):
            position = player.finish_position or i + 1
            print(f"{position}. {player.name}")
            print(f"   Chips: {player.chips}")
            print(f"   Prizas: {player.prize:.2f}")
            print()
    
    def _create_deck(self) -> List[str]:
        """Sukuria kaladę"""
        deck = []
        suits = ['♠', '♥', '♦', '♣']
        ranks = ['2', '3', '4', '5', '6', '7', '8', '9', 'T', 'J', 'Q', 'K', 'A']
        
        for suit in suits:
            for rank in ranks:
                deck.append(f"{rank}{suit}")
        
        return deck
    
    def _save_tournament(self, tournament: Tournament):
        """Išsaugo turnyrą į duomenų bazę"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Išsaugo turnyrą
        cursor.execute('''
            INSERT OR REPLACE INTO tournaments 
            (id, name, tournament_type, status, buy_in, prize_pool, max_players, 
             current_level, small_blind, big_blind, ante, start_time, end_time, winner)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            tournament.id, tournament.name, tournament.tournament_type.value,
            tournament.status.value, tournament.buy_in, tournament.prize_pool,
            tournament.max_players, tournament.current_level, tournament.small_blind,
            tournament.big_blind, tournament.ante, tournament.start_time,
            tournament.end_time, tournament.winner
        ))
        
        # Išsaugo žaidėjus
        cursor.execute('DELETE FROM tournament_players WHERE tournament_id = ?', (tournament.id,))
        
        for player in tournament.players:
            cursor.execute('''
                INSERT INTO tournament_players 
                (tournament_id, player_name, starting_chips, final_chips, position, 
                 finish_position, prize, eliminated)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                tournament.id, player.name, 1000, player.chips, player.position,
                player.finish_position, player.prize, player.eliminated
            ))
        
        conn.commit()
        conn.close()
    
    def _save_hand_history(self, tournament: Tournament, hand_number: int, 
                          pot_size: int, winner: str):
        """Išsaugo rankos istoriją"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO tournament_history 
            (tournament_id, hand_number, level, small_blind, big_blind, pot_size, winner, action_log)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            tournament.id, hand_number, tournament.current_level,
            tournament.small_blind, tournament.big_blind, pot_size, winner, "{}"
        ))
        
        conn.commit()
        conn.close()
    
    def get_tournament_statistics(self) -> Dict:
        """Gauna turnyrų statistikas"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Bendros statistikos
        cursor.execute('''
            SELECT COUNT(*) as total_tournaments,
                   AVG(prize_pool) as avg_prize_pool,
                   COUNT(CASE WHEN status = 'finished' THEN 1 END) as finished_tournaments
            FROM tournaments
        ''')
        
        stats = cursor.fetchone()
        
        # Žaidėjų statistikos
        cursor.execute('''
            SELECT player_name,
                   COUNT(*) as tournaments_played,
                   AVG(finish_position) as avg_position,
                   SUM(prize) as total_prize,
                   COUNT(CASE WHEN finish_position = 1 THEN 1 END) as wins
            FROM tournament_players
            GROUP BY player_name
        ''')
        
        player_stats = cursor.fetchall()
        
        conn.close()
        
        return {
            'total_tournaments': stats[0] or 0,
            'avg_prize_pool': stats[1] or 0,
            'finished_tournaments': stats[2] or 0,
            'players': [
                {
                    'name': row[0],
                    'tournaments_played': row[1],
                    'avg_position': row[2],
                    'total_prize': row[3],
                    'wins': row[4]
                }
                for row in player_stats
            ]
        }

def main():
    """Pagrindinė funkcija"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Tournament System')
    parser.add_argument('--create', action='store_true', help='Sukuria turnyrą')
    parser.add_argument('--start', type=str, help='Pradeda turnyrą')
    parser.add_argument('--statistics', action='store_true', help='Rodo statistikas')
    
    args = parser.parse_args()
    
    tournament_system = TournamentSystem()
    
    if args.create:
        # Sukuria turnyrą
        tournament_id = tournament_system.create_tournament(
            "3-Bot SNG", TournamentType.SNG, 10.0, 3
        )
        
        # Registruoja botus
        tournament_system.register_player(tournament_id, "AggressiveBot", 1000)
        tournament_system.register_player(tournament_id, "ConservativeBot", 1000)
        tournament_system.register_player(tournament_id, "AdaptiveBot", 1000)
        
        # Pradeda turnyrą
        tournament_system.start_tournament(tournament_id)
        
        # Palaukia kol baigsis
        if tournament_id in tournament_system.tournament_threads:
            tournament_system.tournament_threads[tournament_id].join()
    
    elif args.start:
        tournament_system.start_tournament(args.start)
    
    elif args.statistics:
        stats = tournament_system.get_tournament_statistics()
        print("TURNYRŲ STATISTIKOS")
        print("=" * 40)
        print(f"Iš viso turnyrų: {stats['total_tournaments']}")
        print(f"Vidutinis prizo fondas: {stats['avg_prize_pool']:.2f}")
        print(f"Baigtų turnyrų: {stats['finished_tournaments']}")
        print()
        
        for player in stats['players']:
            print(f"{player['name']}:")
            print(f"  Turnyrų: {player['tournaments_played']}")
            print(f"  Vidutinė pozicija: {player['avg_position']:.1f}")
            print(f"  Bendras prizas: {player['total_prize']:.2f}")
            print(f"  Laimėjimai: {player['wins']}")
            print()
    
    else:
        print("Tournament System")
        print("Naudojimas:")
        print("  --create      - Sukuria turnyrą")
        print("  --start ID    - Pradeda turnyrą")
        print("  --statistics  - Rodo statistikas")

if __name__ == "__main__":
    main()

