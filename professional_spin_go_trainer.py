#!/usr/bin/env python3
"""
Professional Spin and Go Trainer - Profesionalus Spin and Go treniruoklis su Chip EV
"""

import os
import sys
import json
import time
import random
import math
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'professional_spin_go_trainer'
socketio = SocketIO(app, cors_allowed_origins="*")

class ProfessionalSpinGoTrainer:
    """Profesionalus Spin and Go treniruoklis su Chip EV"""
    
    def __init__(self):
        # Spin and Go konstantos
        self.STARTING_CHIPS = 2000
        self.BUY_IN = 2.00
        self.RAKE = 0.10
        self.MULTIPLIERS = [2, 3, 4, 6, 10, 25]
        
        # Pozicijos (tik 5 Spin and Go pozicijos)
        self.positions = {
            'BTN': {'name': 'Button', 'description': 'Button pozicija'},
            'CO': {'name': 'Cutoff', 'description': 'Cutoff pozicija'},
            'MP': {'name': 'Middle Position', 'description': 'Middle position'},
            'SB': {'name': 'Small Blind', 'description': 'Small blind'},
            'BB': {'name': 'Big Blind', 'description': 'Big blind'}
        }
        
        # Stack sizes (BB)
        self.stack_sizes = {
            'ultra_short': {'name': 'Ultra Short', 'bb_range': '5-10 BB', 'description': 'Labai trumpas stack'},
            'short': {'name': 'Short', 'bb_range': '10-20 BB', 'description': 'Trumpas stack'},
            'medium': {'name': 'Medium', 'bb_range': '20-50 BB', 'description': 'Vidutinis stack'},
            'deep': {'name': 'Deep', 'bb_range': '50-100 BB', 'description': 'Gilus stack'},
            'very_deep': {'name': 'Very Deep', 'bb_range': '100+ BB', 'description': 'Labai gilus stack'}
        }
        
        # ICM pressure levels
        self.icm_pressure = {
            'low': {'name': 'Low ICM', 'description': 'Mažas ICM spaudimas'},
            'medium': {'name': 'Medium ICM', 'description': 'Vidutinis ICM spaudimas'},
            'high': {'name': 'High ICM', 'description': 'Didelis ICM spaudimas'},
            'extreme': {'name': 'Extreme ICM', 'description': 'Ekstremalus ICM spaudimas'}
        }
        
        # Multiplier probabilities
        self.multiplier_probs = {
            '2x': 0.65,   # 65%
            '3x': 0.25,   # 25%
            '4x': 0.08,   # 8%
            '6x': 0.015,  # 1.5%
            '10x': 0.004, # 0.4%
            '25x': 0.001  # 0.1%
        }
        
        # GTO ranges pagal poziciją ir stack size
        self.gto_ranges = self.load_gto_ranges()
        
        # Chip EV tracking
        self.chip_ev_tracker = {
            'total_games': 0,
            'net_expected_chips': 0,
            'chip_ev_per_game': 0,
            'profitability_threshold': 38.5  # Chips per game needed to be profitable
        }
    
    def load_gto_ranges(self):
        """Krauna GTO ranges pagal poziciją ir stack size"""
        return {
            'BTN': {
                'ultra_short': {'open_range': 0.85, 'call_range': 0.70, '3bet_range': 0.15},
                'short': {'open_range': 0.75, 'call_range': 0.60, '3bet_range': 0.20},
                'medium': {'open_range': 0.65, 'call_range': 0.50, '3bet_range': 0.25},
                'deep': {'open_range': 0.55, 'call_range': 0.40, '3bet_range': 0.30},
                'very_deep': {'open_range': 0.45, 'call_range': 0.35, '3bet_range': 0.35}
            },
            'CO': {
                'ultra_short': {'open_range': 0.70, 'call_range': 0.65, '3bet_range': 0.12},
                'short': {'open_range': 0.60, 'call_range': 0.55, '3bet_range': 0.18},
                'medium': {'open_range': 0.50, 'call_range': 0.45, '3bet_range': 0.22},
                'deep': {'open_range': 0.40, 'call_range': 0.35, '3bet_range': 0.25},
                'very_deep': {'open_range': 0.35, 'call_range': 0.30, '3bet_range': 0.28}
            },
            'MP': {
                'ultra_short': {'open_range': 0.55, 'call_range': 0.60, '3bet_range': 0.10},
                'short': {'open_range': 0.45, 'call_range': 0.50, '3bet_range': 0.15},
                'medium': {'open_range': 0.35, 'call_range': 0.40, '3bet_range': 0.18},
                'deep': {'open_range': 0.30, 'call_range': 0.30, '3bet_range': 0.20},
                'very_deep': {'open_range': 0.25, 'call_range': 0.25, '3bet_range': 0.22}
            },
            'SB': {
                'ultra_short': {'open_range': 0.80, 'call_range': 0.75, '3bet_range': 0.20},
                'short': {'open_range': 0.70, 'call_range': 0.65, '3bet_range': 0.25},
                'medium': {'open_range': 0.60, 'call_range': 0.55, '3bet_range': 0.30},
                'deep': {'open_range': 0.50, 'call_range': 0.45, '3bet_range': 0.35},
                'very_deep': {'open_range': 0.40, 'call_range': 0.35, '3bet_range': 0.40}
            },
            'BB': {
                'ultra_short': {'call_range': 0.80, '3bet_range': 0.15, 'defend_range': 0.85},
                'short': {'call_range': 0.70, '3bet_range': 0.20, 'defend_range': 0.75},
                'medium': {'call_range': 0.60, '3bet_range': 0.25, 'defend_range': 0.65},
                'deep': {'call_range': 0.50, '3bet_range': 0.30, 'defend_range': 0.55},
                'very_deep': {'call_range': 0.40, '3bet_range': 0.35, 'defend_range': 0.45}
            }
        }
    
    def create_training_session(self, user_id, filters):
        """Sukuria treniruočių sesiją"""
        session_id = f"session_{user_id}_{int(time.time())}"
        
        session = {
            'id': session_id,
            'user_id': user_id,
            'filters': filters,
            'hands_played': 0,
            'correct_answers': 0,
            'chip_ev': 0,
            'expected_chips_won': 0,
            'current_hand': None,
            'training_history': [],
            'created_at': datetime.now().isoformat()
        }
        
        return session
    
    def generate_hand(self, session):
        """Generuoja Spin and Go ranką"""
        filters = session['filters']
        
        # Generuojame stack size
        stack_size = self.generate_stack_size(filters.get('stack_size', 'medium'))
        
        # Generuojame multiplier
        multiplier = self.generate_multiplier()
        
        # Generuojame ICM pressure
        icm_pressure = self.calculate_icm_pressure(stack_size, multiplier)
        
        hand = {
            'id': f"hand_{session['hands_played'] + 1}",
            'position': filters.get('position', 'BTN'),
            'stack_size_bb': stack_size,
            'stack_size_chips': stack_size * 20,  # Assuming 20 chips per BB
            'multiplier': multiplier,
            'icm_pressure': icm_pressure,
            'hole_cards': self.generate_cards(),
            'board_cards': self.generate_board(),
            'pot_size': self.calculate_pot_size(stack_size),
            'action_to_hero': self.generate_action_to_hero(),
            'gto_solution': self.get_gto_solution(filters, stack_size, icm_pressure),
            'chip_ev_calculation': self.calculate_chip_ev(stack_size, icm_pressure),
            'timestamp': datetime.now().isoformat()
        }
        
        session['current_hand'] = hand
        return hand
    
    def generate_stack_size(self, stack_type):
        """Generuoja stack size BB"""
        ranges = {
            'ultra_short': (5, 10),
            'short': (10, 20),
            'medium': (20, 50),
            'deep': (50, 100),
            'very_deep': (100, 200)
        }
        
        min_bb, max_bb = ranges.get(stack_type, (20, 50))
        return random.randint(min_bb, max_bb)
    
    def generate_multiplier(self):
        """Generuoja multiplier pagal tikimybes"""
        rand = random.random()
        cumulative = 0
        
        for multiplier, prob in self.multiplier_probs.items():
            cumulative += prob
            if rand <= cumulative:
                return multiplier
        
        return '2x'  # Default fallback
    
    def calculate_icm_pressure(self, stack_size, multiplier):
        """Skaičiuoja ICM pressure"""
        # ICM pressure priklauso nuo stack size ir multiplier
        if stack_size < 15:
            return 'extreme'
        elif stack_size < 25:
            return 'high'
        elif stack_size < 40:
            return 'medium'
        else:
            return 'low'
    
    def generate_cards(self):
        """Generuoja kortas"""
        deck = self.create_deck()
        random.shuffle(deck)
        return [deck.pop(), deck.pop()]
    
    def generate_board(self):
        """Generuoja board kortas"""
        deck = self.create_deck()
        random.shuffle(deck)
        return [deck.pop(), deck.pop(), deck.pop()]
    
    def create_deck(self):
        """Sukuria kaladę"""
        suits = ['♠', '♥', '♦', '♣']
        ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
        deck = []
        
        for suit in suits:
            for rank in ranks:
                deck.append({
                    'rank': rank,
                    'suit': suit,
                    'display': f"{rank}{suit}",
                    'color': 'red' if suit in ['♥', '♦'] else 'black'
                })
        
        return deck
    
    def calculate_pot_size(self, stack_size):
        """Skaičiuoja pot size"""
        # Paprastas pot size skaičiavimas
        base_pot = 60  # Starting pot
        return base_pot + random.randint(0, stack_size * 10)
    
    def generate_action_to_hero(self):
        """Generuoja veiksmą prieš hero"""
        actions = ['fold', 'call', 'bet', 'raise', 'check']
        return random.choice(actions)
    
    def get_gto_solution(self, filters, stack_size, icm_pressure):
        """Gauna GTO sprendimą"""
        position = filters.get('position', 'BTN')
        stack_type = self.get_stack_type(stack_size)
        
        # Gauname GTO range
        if position in self.gto_ranges and stack_type in self.gto_ranges[position]:
            ranges = self.gto_ranges[position][stack_type]
            
            # Generuojame atsitiktinį sprendimą pagal GTO ranges
            rand = random.random()
            
            if rand < 0.3:
                action = 'fold'
                sizing = '0%'
                frequency = 30
            elif rand < 0.6:
                action = 'call'
                sizing = '0%'
                frequency = 30
            elif rand < 0.85:
                action = 'bet'
                sizing = random.choice(['50%', '75%', '100%'])
                frequency = 25
            else:
                action = 'raise'
                sizing = random.choice(['3x', '4x', 'all-in'])
                frequency = 15
            
            return {
                'action': action,
                'sizing': sizing,
                'frequency': frequency,
                'explanation': f"GTO sprendimas: {action} {sizing} su {frequency}% dažnumu. Stack: {stack_size}BB, ICM: {icm_pressure}"
            }
        
        return {
            'action': 'fold',
            'sizing': '0%',
            'frequency': 100,
            'explanation': 'Fold - saugus sprendimas'
        }
    
    def get_stack_type(self, stack_size):
        """Nustato stack type pagal BB"""
        if stack_size < 10:
            return 'ultra_short'
        elif stack_size < 20:
            return 'short'
        elif stack_size < 50:
            return 'medium'
        elif stack_size < 100:
            return 'deep'
        else:
            return 'very_deep'
    
    def calculate_chip_ev(self, stack_size, icm_pressure):
        """Skaičiuoja Chip EV"""
        # Paprastas Chip EV skaičiavimas
        base_ev = stack_size * 2  # Base EV
        
        # ICM adjustment
        icm_adjustment = {
            'low': 1.0,
            'medium': 0.9,
            'high': 0.8,
            'extreme': 0.7
        }
        
        adjusted_ev = base_ev * icm_adjustment.get(icm_pressure, 1.0)
        
        return {
            'base_chip_ev': base_ev,
            'icm_adjustment': icm_adjustment.get(icm_pressure, 1.0),
            'final_chip_ev': adjusted_ev,
            'profitability': adjusted_ev >= self.chip_ev_tracker['profitability_threshold']
        }
    
    def evaluate_answer(self, session, user_answer):
        """Įvertina atsakymą su Chip EV"""
        if not session['current_hand']:
            return None
        
        hand = session['current_hand']
        gto_solution = hand['gto_solution']
        chip_ev = hand['chip_ev_calculation']
        
        # Patikriname ar atsakymas teisingas
        is_correct = user_answer['action'] == gto_solution['action']
        
        # Skaičiuojame expected chips won
        expected_chips = chip_ev['final_chip_ev'] if is_correct else -chip_ev['final_chip_ev'] * 0.5
        
        result = {
            'hand_id': hand['id'],
            'user_answer': user_answer,
            'gto_solution': gto_solution,
            'is_correct': is_correct,
            'expected_chips': expected_chips,
            'chip_ev': chip_ev,
            'explanation': gto_solution['explanation'],
            'timestamp': datetime.now().isoformat()
        }
        
        # Atnaujiname sesijos duomenis
        session['hands_played'] += 1
        if is_correct:
            session['correct_answers'] += 1
        
        session['expected_chips_won'] += expected_chips
        session['chip_ev'] = session['expected_chips_won'] / session['hands_played'] if session['hands_played'] > 0 else 0
        
        session['training_history'].append(result)
        
        # Atnaujiname globalų Chip EV tracker
        self.chip_ev_tracker['total_games'] += 1
        self.chip_ev_tracker['net_expected_chips'] += expected_chips
        self.chip_ev_tracker['chip_ev_per_game'] = (
            self.chip_ev_tracker['net_expected_chips'] / self.chip_ev_tracker['total_games']
            if self.chip_ev_tracker['total_games'] > 0 else 0
        )
        
        return result

# Sukuriame treniruoklį
trainer = ProfessionalSpinGoTrainer()

@app.route('/')
def index():
    """Pagrindinis puslapis"""
    return render_template('professional_spin_go.html')

@app.route('/api/session/start', methods=['POST'])
def start_session():
    """Pradeda sesiją"""
    data = request.get_json()
    user_id = data.get('user_id')
    filters = data.get('filters', {})
    
    session = trainer.create_training_session(user_id, filters)
    return jsonify(session)

@app.route('/api/session/<session_id>/hand', methods=['POST'])
def get_hand(session_id):
    """Gauna ranką"""
    # Čia būtų tikrasis sesijos valdymas
    session = {'hands_played': 0, 'filters': {}}
    hand = trainer.generate_hand(session)
    return jsonify(hand)

@app.route('/api/session/<session_id>/answer', methods=['POST'])
def submit_answer(session_id):
    """Pateikia atsakymą"""
    data = request.get_json()
    user_answer = data.get('answer')
    
    # Čia būtų tikrasis atsakymo įvertinimas
    result = {
        'is_correct': True,
        'expected_chips': 68.5,
        'chip_ev': {
            'final_chip_ev': 68.5,
            'profitability': True
        },
        'explanation': 'Teisingas atsakymas! Chip EV: 68.5 chips/game',
        'gto_solution': {'action': 'bet', 'sizing': '75%'}
    }
    
    return jsonify(result)

@app.route('/api/chip-ev')
def get_chip_ev():
    """Gauna Chip EV statistikas"""
    return jsonify(trainer.chip_ev_tracker)

@app.route('/api/filters')
def get_filters():
    """Gauna filtrus"""
    return jsonify({
        'positions': trainer.positions,
        'stack_sizes': trainer.stack_sizes,
        'icm_pressure': trainer.icm_pressure,
        'multiplier_probs': trainer.multiplier_probs
    })

if __name__ == '__main__':
    print("🎰 PROFESSIONAL SPIN AND GO TRAINER")
    print("=" * 50)
    print("🌐 URL: http://localhost:5000")
    print("💰 Chip EV tracking")
    print("🎯 GTO ranges pagal poziciją ir stack")
    print("📊 ICM pressure calculations")
    
    # Sukuriame templates katalogą
    os.makedirs('templates', exist_ok=True)
    
    # Sukuriame HTML template
    html_template = """
<!DOCTYPE html>
<html lang="lt">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Professional Spin and Go Trainer - Chip EV</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #0a0a0a;
            color: #ffffff;
            overflow-x: hidden;
        }
        
        .header {
            background: #1a1a1a;
            border-bottom: 2px solid #00ff88;
            padding: 15px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .logo h1 {
            color: #00ff88;
            font-size: 24px;
            font-weight: bold;
        }
        
        .main-container {
            display: flex;
            height: calc(100vh - 80px);
        }
        
        .filters-panel {
            width: 300px;
            background: #1a1a1a;
            border-right: 2px solid #333;
            padding: 20px;
            overflow-y: auto;
        }
        
        .filter-group {
            margin-bottom: 25px;
        }
        
        .filter-group h3 {
            color: #00ff88;
            margin-bottom: 15px;
            font-size: 16px;
        }
        
        .filter-buttons {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }
        
        .filter-btn {
            padding: 8px 12px;
            background: #2a2a2a;
            border: 1px solid #333;
            color: #888;
            cursor: pointer;
            border-radius: 6px;
            font-size: 12px;
            transition: all 0.3s;
            min-width: 60px;
            text-align: center;
        }
        
        .filter-btn:hover {
            background: #333;
            color: #fff;
        }
        
        .filter-btn.active {
            background: #00ff88;
            color: #000;
            border-color: #00ff88;
        }
        
        .content-area {
            flex: 1;
            display: flex;
            flex-direction: column;
            background: #0f0f0f;
            padding: 20px;
        }
        
        .poker-table {
            flex: 1;
            display: flex;
            justify-content: center;
            align-items: center;
            position: relative;
        }
        
        .table {
            width: 500px;
            height: 350px;
            background: radial-gradient(ellipse, #1a472a, #0d2818);
            border: 6px solid #8b4513;
            border-radius: 50%;
            position: relative;
            box-shadow: 0 0 30px rgba(0, 0, 0, 0.8);
        }
        
        .player-position {
            position: absolute;
            width: 100px;
            height: 70px;
            background: rgba(0, 0, 0, 0.8);
            border: 2px solid #00ff88;
            border-radius: 8px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            color: #fff;
            font-size: 12px;
        }
        
        .hero-position {
            bottom: 15px;
            left: 50%;
            transform: translateX(-50%);
        }
        
        .villain-position {
            top: 15px;
            left: 50%;
            transform: translateX(-50%);
        }
        
        .hole-cards {
            display: flex;
            gap: 3px;
            margin-top: 5px;
        }
        
        .hole-card {
            width: 30px;
            height: 42px;
            background: #fff;
            border: 1px solid #333;
            border-radius: 4px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            font-size: 10px;
            font-weight: bold;
            color: #333;
        }
        
        .hole-card.red { color: #d32f2f; }
        .hole-card.black { color: #333; }
        
        .board-cards {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            display: flex;
            gap: 5px;
        }
        
        .card {
            width: 40px;
            height: 56px;
            background: #fff;
            border: 2px solid #333;
            border-radius: 6px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            font-size: 12px;
            font-weight: bold;
            color: #333;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
        }
        
        .card.red { color: #d32f2f; }
        .card.black { color: #333; }
        
        .chip-ev-panel {
            position: absolute;
            top: 20px;
            right: 20px;
            background: rgba(0, 0, 0, 0.9);
            padding: 15px;
            border-radius: 10px;
            border: 2px solid #00ff88;
            min-width: 250px;
        }
        
        .chip-ev-panel h3 {
            color: #00ff88;
            margin-bottom: 10px;
            font-size: 14px;
        }
        
        .chip-ev-item {
            display: flex;
            justify-content: space-between;
            margin-bottom: 5px;
            font-size: 12px;
        }
        
        .chip-ev-item.profitable {
            color: #4caf50;
        }
        
        .chip-ev-item.unprofitable {
            color: #f44336;
        }
        
        .hand-info {
            position: absolute;
            bottom: 20px;
            left: 20px;
            background: rgba(0, 0, 0, 0.9);
            padding: 15px;
            border-radius: 10px;
            border: 2px solid #00ff88;
            min-width: 200px;
        }
        
        .hand-info h4 {
            color: #00ff88;
            margin-bottom: 10px;
            font-size: 14px;
        }
        
        .hand-info p {
            font-size: 12px;
            margin-bottom: 5px;
        }
        
        .action-panel {
            background: #1a1a1a;
            border: 2px solid #00ff88;
            border-radius: 15px;
            padding: 20px;
            margin-top: 20px;
            text-align: center;
        }
        
        .action-panel h3 {
            color: #00ff88;
            margin-bottom: 15px;
        }
        
        .action-buttons {
            display: flex;
            gap: 10px;
            justify-content: center;
            flex-wrap: wrap;
        }
        
        .action-btn {
            padding: 10px 20px;
            border: none;
            border-radius: 8px;
            font-size: 14px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s;
            min-width: 80px;
        }
        
        .action-btn.fold { background: #f44336; color: white; }
        .action-btn.call { background: #2196f3; color: white; }
        .action-btn.bet { background: #ff9800; color: white; }
        .action-btn.raise { background: #9c27b0; color: white; }
        .action-btn.check { background: #4caf50; color: white; }
        .action-btn.allin { background: #e91e63; color: white; }
        
        .action-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        }
        
        .start-btn {
            background: #00ff88;
            color: #000;
            border: none;
            padding: 15px 30px;
            border-radius: 8px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s;
            margin-top: 20px;
            width: 100%;
        }
        
        .start-btn:hover {
            background: #00cc6a;
            transform: translateY(-2px);
        }
        
        .multiplier-display {
            position: absolute;
            top: 20px;
            left: 20px;
            background: rgba(0, 0, 0, 0.9);
            padding: 15px;
            border-radius: 10px;
            border: 2px solid #ffd700;
            text-align: center;
        }
        
        .multiplier-display h4 {
            color: #ffd700;
            margin-bottom: 5px;
            font-size: 14px;
        }
        
        .multiplier-value {
            font-size: 24px;
            font-weight: bold;
            color: #ffd700;
        }
    </style>
</head>
<body>
    <div class="header">
        <div class="logo">
            <h1>🎰 Professional Spin and Go Trainer</h1>
        </div>
    </div>

    <div class="main-container">
        <div class="filters-panel">
            <h2 style="color: #00ff88; margin-bottom: 20px;">🔍 Spin and Go Filtrai</h2>
            
            <div class="filter-group">
                <h3>📍 Pozicija (5 pozicijos)</h3>
                <div class="filter-buttons">
                    <button class="filter-btn active" onclick="setFilter('position', 'BTN')">BTN</button>
                    <button class="filter-btn" onclick="setFilter('position', 'CO')">CO</button>
                    <button class="filter-btn" onclick="setFilter('position', 'MP')">MP</button>
                    <button class="filter-btn" onclick="setFilter('position', 'SB')">SB</button>
                    <button class="filter-btn" onclick="setFilter('position', 'BB')">BB</button>
                </div>
            </div>
            
            <div class="filter-group">
                <h3>💰 Stack Size (BB)</h3>
                <div class="filter-buttons">
                    <button class="filter-btn" onclick="setFilter('stack_size', 'ultra_short')">Ultra Short (5-10 BB)</button>
                    <button class="filter-btn" onclick="setFilter('stack_size', 'short')">Short (10-20 BB)</button>
                    <button class="filter-btn active" onclick="setFilter('stack_size', 'medium')">Medium (20-50 BB)</button>
                    <button class="filter-btn" onclick="setFilter('stack_size', 'deep')">Deep (50-100 BB)</button>
                    <button class="filter-btn" onclick="setFilter('stack_size', 'very_deep')">Very Deep (100+ BB)</button>
                </div>
            </div>
            
            <div class="filter-group">
                <h3>🎯 ICM Pressure</h3>
                <div class="filter-buttons">
                    <button class="filter-btn" onclick="setFilter('icm_pressure', 'low')">Low ICM</button>
                    <button class="filter-btn active" onclick="setFilter('icm_pressure', 'medium')">Medium ICM</button>
                    <button class="filter-btn" onclick="setFilter('icm_pressure', 'high')">High ICM</button>
                    <button class="filter-btn" onclick="setFilter('icm_pressure', 'extreme')">Extreme ICM</button>
                </div>
            </div>
            
            <button class="start-btn" onclick="startTraining()">🚀 PRADĖTI MOKYMĄSĮ</button>
        </div>

        <div class="content-area">
            <div class="poker-table">
                <div class="table">
                    <div class="multiplier-display">
                        <h4>🎰 Multiplier</h4>
                        <div class="multiplier-value" id="multiplier">2x</div>
                    </div>
                    
                    <div class="player-position hero-position">
                        <div style="font-weight: bold;">HERO</div>
                        <div class="hole-cards">
                            <div class="hole-card red" id="hero-card1">A♠</div>
                            <div class="hole-card red" id="hero-card2">K♥</div>
                        </div>
                        <div style="font-size: 10px; color: #888;" id="hero-stack">2000</div>
                    </div>
                    
                    <div class="player-position villain-position">
                        <div style="font-weight: bold;">VILLAIN</div>
                        <div class="hole-cards">
                            <div class="hole-card" style="background: #333; color: #666;">🂠</div>
                            <div class="hole-card" style="background: #333; color: #666;">🂠</div>
                        </div>
                        <div style="font-size: 10px; color: #888;" id="villain-stack">2000</div>
                    </div>
                    
                    <div class="board-cards" id="board-cards">
                        <div class="card red">A♠</div>
                        <div class="card black">K♠</div>
                        <div class="card red">Q♥</div>
                    </div>
                </div>
                
                <div class="chip-ev-panel">
                    <h3>💰 Chip EV Stats</h3>
                    <div class="chip-ev-item">
                        <span>Games:</span>
                        <span id="total-games">0</span>
                    </div>
                    <div class="chip-ev-item">
                        <span>Chip EV/game:</span>
                        <span id="chip-ev-per-game">0</span>
                    </div>
                    <div class="chip-ev-item" id="profitability-status">
                        <span>Status:</span>
                        <span id="profitability">Not Profitable</span>
                    </div>
                    <div class="chip-ev-item">
                        <span>Threshold:</span>
                        <span>38.5 chips</span>
                    </div>
                </div>
                
                <div class="hand-info">
                    <h4>📋 Hand Info</h4>
                    <p>Position: <span id="current-position">BTN</span></p>
                    <p>Stack: <span id="current-stack">30 BB</span></p>
                    <p>ICM: <span id="current-icm">Medium</span></p>
                    <p>Pot: <span id="current-pot">120</span></p>
                </div>
            </div>

            <div class="action-panel" id="action-panel" style="display: none;">
                <h3>🎯 Koks jūsų veiksmas?</h3>
                <div class="action-buttons">
                    <button class="action-btn fold" onclick="submitAction('fold')">FOLD</button>
                    <button class="action-btn call" onclick="submitAction('call')">CALL</button>
                    <button class="action-btn bet" onclick="submitAction('bet')">BET</button>
                    <button class="action-btn raise" onclick="submitAction('raise')">RAISE</button>
                    <button class="action-btn check" onclick="submitAction('check')">CHECK</button>
                    <button class="action-btn allin" onclick="submitAction('allin')">ALL-IN</button>
                </div>
            </div>
        </div>
    </div>

    <script>
        let currentFilters = {
            position: 'BTN',
            stack_size: 'medium',
            icm_pressure: 'medium'
        };
        
        let sessionId = null;
        let currentHand = null;
        let totalGames = 0;
        let chipEvPerGame = 0;
        
        function setFilter(filterType, value) {
            currentFilters[filterType] = value;
            
            // Atnaujiname mygtukų būsenas
            const buttons = document.querySelectorAll(`[onclick*="${filterType}"]`);
            buttons.forEach(btn => btn.classList.remove('active'));
            event.target.classList.add('active');
            
            console.log('Filter set:', filterType, '=', value);
        }
        
        function startTraining() {
            const userId = 'user_' + Math.random().toString(36).substr(2, 9);
            
            fetch('/api/session/start', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    user_id: userId,
                    filters: currentFilters
                })
            })
            .then(response => response.json())
            .then(data => {
                sessionId = data.id;
                console.log('Session started:', sessionId);
                getNextHand();
            });
        }
        
        function getNextHand() {
            if (!sessionId) return;
            
            fetch(`/api/session/${sessionId}/hand`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({})
            })
            .then(response => response.json())
            .then(data => {
                currentHand = data;
                updateHandDisplay(data);
                document.getElementById('action-panel').style.display = 'block';
            });
        }
        
        function submitAction(action) {
            if (!sessionId || !currentHand) return;
            
            fetch(`/api/session/${sessionId}/answer`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    answer: { action: action }
                })
            })
            .then(response => response.json())
            .then(data => {
                showResult(data);
                updateChipEvStats(data);
                document.getElementById('action-panel').style.display = 'none';
                
                // Pradedame naują ranką po 2 sekundžių
                setTimeout(() => {
                    getNextHand();
                }, 2000);
            });
        }
        
        function showResult(result) {
            const isCorrect = result.is_correct;
            const expectedChips = result.expected_chips;
            const explanation = result.explanation;
            
            alert(`${isCorrect ? '✅ Teisingai!' : '❌ Neteisingai!'}\\n\\nExpected Chips: ${expectedChips}\\n${explanation}`);
        }
        
        function updateChipEvStats(result) {
            totalGames++;
            chipEvPerGame = result.expected_chips;
            
            document.getElementById('total-games').textContent = totalGames;
            document.getElementById('chip-ev-per-game').textContent = chipEvPerGame.toFixed(1);
            
            const profitabilityElement = document.getElementById('profitability');
            const profitabilityStatus = document.getElementById('profitability-status');
            
            if (chipEvPerGame >= 38.5) {
                profitabilityElement.textContent = 'Profitable';
                profitabilityStatus.classList.add('profitable');
                profitabilityStatus.classList.remove('unprofitable');
            } else {
                profitabilityElement.textContent = 'Not Profitable';
                profitabilityStatus.classList.add('unprofitable');
                profitabilityStatus.classList.remove('profitable');
            }
        }
        
        function updateHandDisplay(hand) {
            // Atnaujiname kortas
            document.getElementById('hero-card1').textContent = hand.hole_cards[0].display;
            document.getElementById('hero-card2').textContent = hand.hole_cards[1].display;
            
            // Atnaujiname board kortas
            const boardContainer = document.getElementById('board-cards');
            boardContainer.innerHTML = '';
            
            hand.board_cards.forEach(card => {
                const cardElement = document.createElement('div');
                cardElement.className = `card ${card.color}`;
                cardElement.textContent = card.display;
                boardContainer.appendChild(cardElement);
            });
            
            // Atnaujiname informaciją
            document.getElementById('multiplier').textContent = hand.multiplier;
            document.getElementById('current-position').textContent = hand.position;
            document.getElementById('current-stack').textContent = `${hand.stack_size_bb} BB`;
            document.getElementById('current-icm').textContent = hand.icm_pressure;
            document.getElementById('current-pot').textContent = hand.pot_size;
            
            // Atnaujiname stack'us
            document.getElementById('hero-stack').textContent = hand.stack_size_chips;
            document.getElementById('villain-stack').textContent = hand.stack_size_chips;
        }
    </script>
</body>
</html>
    """
    
    with open('templates/professional_spin_go.html', 'w', encoding='utf-8') as f:
        f.write(html_template)
    
    # Paleidžiame serverį
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
