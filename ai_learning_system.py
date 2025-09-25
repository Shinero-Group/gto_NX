#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pažangus AI Mokymosi Sistema
Mokosi be klaidų ir tobulina strategijas
"""

import numpy as np
import sqlite3
import json
import pickle
import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import random
from collections import defaultdict, deque
import threading
import time

@dataclass
class GameState:
    """Žaidimo būsenos reprezentacija"""
    hand_strength: float
    position: int  # 0=early, 1=middle, 2=late, 3=blinds
    pot_size: int
    bet_to_call: int
    stack_size: int
    opponents_count: int
    board_cards: List[str]
    round_name: str  # preflop, flop, turn, river

@dataclass
class Action:
    """Veiksmo reprezentacija"""
    action_type: str  # fold, call, raise, all_in
    bet_size: int
    success: bool
    reward: float

class NeuralNetwork:
    """Paprastas neuroninis tinklas"""
    
    def __init__(self, input_size: int, hidden_size: int, output_size: int):
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size
        
        # Inicializuoja svorius
        self.W1 = np.random.randn(input_size, hidden_size) * 0.1
        self.b1 = np.zeros((1, hidden_size))
        self.W2 = np.random.randn(hidden_size, output_size) * 0.1
        self.b2 = np.zeros((1, output_size))
        
        # Mokymosi parametrai
        self.learning_rate = 0.01
        self.momentum = 0.9
        
        # Momentum gradientai
        self.dW1 = np.zeros_like(self.W1)
        self.db1 = np.zeros_like(self.b1)
        self.dW2 = np.zeros_like(self.W2)
        self.db2 = np.zeros_like(self.b2)
    
    def forward(self, X: np.ndarray) -> np.ndarray:
        """Pirmyn sklidimas"""
        self.z1 = np.dot(X, self.W1) + self.b1
        self.a1 = np.tanh(self.z1)
        
        self.z2 = np.dot(self.a1, self.W2) + self.b2
        self.a2 = self.softmax(self.z2)
        
        return self.a2
    
    def softmax(self, x: np.ndarray) -> np.ndarray:
        """Softmax aktyvacijos funkcija"""
        exp_x = np.exp(x - np.max(x, axis=1, keepdims=True))
        return exp_x / np.sum(exp_x, axis=1, keepdims=True)
    
    def backward(self, X: np.ndarray, y: np.ndarray, output: np.ndarray):
        """Atgalinio sklidimo algoritmas"""
        m = X.shape[0]
        
        # Output layer gradientai
        dz2 = output - y
        dW2 = (1/m) * np.dot(self.a1.T, dz2)
        db2 = (1/m) * np.sum(dz2, axis=0, keepdims=True)
        
        # Hidden layer gradientai
        da1 = np.dot(dz2, self.W2.T)
        dz1 = da1 * (1 - np.tanh(self.z1) ** 2)
        dW1 = (1/m) * np.dot(X.T, dz1)
        db1 = (1/m) * np.sum(dz1, axis=0, keepdims=True)
        
        # Atnaujina svorius su momentum
        self.dW1 = self.momentum * self.dW1 + self.learning_rate * dW1
        self.db1 = self.momentum * self.db1 + self.learning_rate * db1
        self.dW2 = self.momentum * self.dW2 + self.learning_rate * dW2
        self.db2 = self.momentum * self.db2 + self.learning_rate * db2
        
        self.W1 -= self.dW1
        self.b1 -= self.db1
        self.W2 -= self.dW2
        self.b2 -= self.db2
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Prognozuoja veiksmus"""
        return self.forward(X)
    
    def save(self, filepath: str):
        """Išsaugo modelį"""
        model_data = {
            'W1': self.W1,
            'b1': self.b1,
            'W2': self.W2,
            'b2': self.b2,
            'input_size': self.input_size,
            'hidden_size': self.hidden_size,
            'output_size': self.output_size
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load(self, filepath: str):
        """Krauna modelį"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.W1 = model_data['W1']
        self.b1 = model_data['b1']
        self.W2 = model_data['W2']
        self.b2 = model_data['b2']
        self.input_size = model_data['input_size']
        self.hidden_size = model_data['hidden_size']
        self.output_size = model_data['output_size']

class QLearningAgent:
    """Q-Learning agentas"""
    
    def __init__(self, state_size: int, action_size: int, learning_rate: float = 0.1):
        self.state_size = state_size
        self.action_size = action_size
        self.learning_rate = learning_rate
        self.epsilon = 1.0  # Exploration rate
        self.epsilon_min = 0.01
        self.epsilon_decay = 0.995
        self.gamma = 0.95  # Discount factor
        
        # Q-table
        self.q_table = defaultdict(lambda: np.zeros(action_size))
        
        # Experience replay
        self.memory = deque(maxlen=10000)
        self.batch_size = 32
    
    def get_state_key(self, state: GameState) -> str:
        """Konvertuoja būseną į raktą"""
        # Diskrečiai kvantuoja būseną
        hand_strength_bucket = int(state.hand_strength * 10)
        pot_size_bucket = min(int(state.pot_size / 100), 20)
        bet_to_call_bucket = min(int(state.bet_to_call / 50), 10)
        stack_size_bucket = min(int(state.stack_size / 200), 10)
        
        return f"{hand_strength_bucket}_{state.position}_{pot_size_bucket}_{bet_to_call_bucket}_{stack_size_bucket}_{state.opponents_count}_{state.round_name}"
    
    def choose_action(self, state: GameState) -> int:
        """Pasirenka veiksmą"""
        state_key = self.get_state_key(state)
        
        if np.random.random() <= self.epsilon:
            return random.randrange(self.action_size)
        
        return np.argmax(self.q_table[state_key])
    
    def remember(self, state: GameState, action: int, reward: float, next_state: GameState, done: bool):
        """Išsaugo patirtį"""
        state_key = self.get_state_key(state)
        next_state_key = self.get_state_key(next_state)
        
        self.memory.append((state_key, action, reward, next_state_key, done))
    
    def replay(self):
        """Mokosi iš patirties"""
        if len(self.memory) < self.batch_size:
            return
        
        batch = random.sample(self.memory, self.batch_size)
        
        for state_key, action, reward, next_state_key, done in batch:
            target = reward
            if not done:
                target = reward + self.gamma * np.amax(self.q_table[next_state_key])
            
            self.q_table[state_key][action] = (1 - self.learning_rate) * self.q_table[state_key][action] + self.learning_rate * target
        
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

class AdvancedAILearningSystem:
    """Pažangus AI mokymosi sistema"""
    
    def __init__(self):
        self.db_path = "data/ai_learning.db"
        self.models_path = "models"
        self.init_database()
        self.init_models()
        
        # Mokymosi duomenys
        self.training_data = []
        self.validation_data = []
        
        # Threading
        self.learning_lock = threading.Lock()
        self.is_learning = False
    
    def init_database(self):
        """Sukuria duomenų bazę"""
        os.makedirs("data", exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Mokymosi duomenys
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS training_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                game_state TEXT,
                action_taken TEXT,
                reward REAL,
                success BOOLEAN,
                bot_name TEXT,
                hand_number INTEGER
            )
        ''')
        
        # Modelio versijos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS model_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_name TEXT,
                version INTEGER,
                accuracy REAL,
                created_at DATETIME,
                file_path TEXT
            )
        ''')
        
        # Mokymosi metrikos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS learning_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                model_name TEXT,
                epoch INTEGER,
                loss REAL,
                accuracy REAL,
                validation_loss REAL,
                validation_accuracy REAL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def init_models(self):
        """Inicializuoja modelius"""
        os.makedirs(self.models_path, exist_ok=True)
        
        # Sukuria neuroninį tinklą
        self.neural_network = NeuralNetwork(
            input_size=8,  # GameState parametrų skaičius
            hidden_size=64,
            output_size=4  # fold, call, raise, all_in
        )
        
        # Sukuria Q-Learning agentą
        self.q_learning_agent = QLearningAgent(
            state_size=8,
            action_size=4
        )
        
        # Bandoma krauti išsaugotus modelius
        self.load_models()
    
    def state_to_vector(self, state: GameState) -> np.ndarray:
        """Konvertuoja būseną į vektorių"""
        # Normalizuoja duomenis
        hand_strength = state.hand_strength
        position = state.position / 3.0  # Normalizuoja 0-1
        pot_size = min(state.pot_size / 1000.0, 1.0)  # Normalizuoja 0-1
        bet_to_call = min(state.bet_to_call / 500.0, 1.0)  # Normalizuoja 0-1
        stack_size = min(state.stack_size / 2000.0, 1.0)  # Normalizuoja 0-1
        opponents_count = state.opponents_count / 5.0  # Normalizuoja 0-1
        board_cards_count = len(state.board_cards) / 5.0  # Normalizuoja 0-1
        
        # Round encoding
        round_encoding = {
            'preflop': 0.0,
            'flop': 0.25,
            'turn': 0.5,
            'river': 0.75
        }
        round_value = round_encoding.get(state.round_name, 0.0)
        
        return np.array([
            hand_strength, position, pot_size, bet_to_call,
            stack_size, opponents_count, board_cards_count, round_value
        ]).reshape(1, -1)
    
    def action_to_vector(self, action: str) -> np.ndarray:
        """Konvertuoja veiksmą į vektorių"""
        action_encoding = {
            'fold': [1, 0, 0, 0],
            'call': [0, 1, 0, 0],
            'raise': [0, 0, 1, 0],
            'all_in': [0, 0, 0, 1]
        }
        return np.array(action_encoding.get(action, [0, 0, 0, 0])).reshape(1, -1)
    
    def calculate_reward(self, state: GameState, action: Action, next_state: Optional[GameState] = None) -> float:
        """Skaičiuoja atlygį"""
        reward = 0.0
        
        # Bazinis atlygis pagal veiksmą
        if action.success:
            if action.action_type == 'fold':
                reward += 0.1  # Mažas teigiamas atlygis už teisingą fold
            elif action.action_type == 'call':
                reward += 0.3
            elif action.action_type == 'raise':
                reward += 0.5
            elif action.action_type == 'all_in':
                reward += 1.0
        else:
            reward -= 0.5  # Neigiamas atlygis už nesėkmingą veiksmą
        
        # Papildomas atlygis pagal rankos stiprumą
        if action.action_type in ['call', 'raise', 'all_in']:
            if state.hand_strength > 0.8:
                reward += 0.2
            elif state.hand_strength < 0.3:
                reward -= 0.3
        
        # Pozicijos atlygis
        if state.position >= 2:  # Late position
            if action.action_type in ['raise', 'all_in']:
                reward += 0.1
        
        # Pot odds atlygis
        if state.bet_to_call > 0:
            pot_odds = state.pot_size / (state.pot_size + state.bet_to_call)
            if pot_odds > 0.5 and action.action_type == 'call':
                reward += 0.2
            elif pot_odds < 0.3 and action.action_type == 'call':
                reward -= 0.2
        
        return reward
    
    def add_training_data(self, state: GameState, action: Action, next_state: Optional[GameState] = None, bot_name: str = "Unknown"):
        """Prideda mokymosi duomenis"""
        reward = self.calculate_reward(state, action, next_state)
        
        with self.learning_lock:
            self.training_data.append({
                'state': state,
                'action': action,
                'reward': reward,
                'next_state': next_state,
                'bot_name': bot_name,
                'timestamp': datetime.now()
            })
            
            # Išsaugo į duomenų bazę
            self._save_training_data(state, action, reward, bot_name)
    
    def _save_training_data(self, state: GameState, action: Action, reward: float, bot_name: str):
        """Išsaugo mokymosi duomenis į duomenų bazę"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO training_data (timestamp, game_state, action_taken, reward, success, bot_name, hand_number)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now(),
            json.dumps({
                'hand_strength': state.hand_strength,
                'position': state.position,
                'pot_size': state.pot_size,
                'bet_to_call': state.bet_to_call,
                'stack_size': state.stack_size,
                'opponents_count': state.opponents_count,
                'board_cards': state.board_cards,
                'round_name': state.round_name
            }),
            json.dumps({
                'action_type': action.action_type,
                'bet_size': action.bet_size,
                'success': action.success,
                'reward': action.reward
            }),
            reward,
            action.success,
            bot_name,
            0  # hand_number
        ))
        
        conn.commit()
        conn.close()
    
    def train_neural_network(self, epochs: int = 100):
        """Mokina neuroninį tinklą"""
        if len(self.training_data) < 100:
            print("Nepakanka mokymosi duomenų")
            return
        
        print(f"Mokina neuroninį tinklą su {len(self.training_data)} duomenimis...")
        
        # Paruošia duomenis
        X = []
        y = []
        
        for data in self.training_data:
            state_vector = self.state_to_vector(data['state'])
            action_vector = self.action_to_vector(data['action'].action_type)
            
            X.append(state_vector.flatten())
            y.append(action_vector.flatten())
        
        X = np.array(X)
        y = np.array(y)
        
        # Mokymas
        for epoch in range(epochs):
            # Forward pass
            output = self.neural_network.forward(X)
            
            # Skaičiuoja loss
            loss = np.mean(np.sum((output - y) ** 2, axis=1))
            
            # Backward pass
            self.neural_network.backward(X, y, output)
            
            if epoch % 10 == 0:
                print(f"Epoch {epoch}, Loss: {loss:.4f}")
                
                # Išsaugo metrikas
                self._save_learning_metrics("neural_network", epoch, loss, 0, 0, 0)
        
        # Išsaugo modelį
        self.save_models()
        print("Neuroninis tinklas išmokytas!")
    
    def train_q_learning(self, episodes: int = 1000):
        """Mokina Q-Learning agentą"""
        print(f"Mokina Q-Learning agentą su {episodes} epizodais...")
        
        for episode in range(episodes):
            # Simuliuoja epizodą
            state = self._generate_random_state()
            
            for step in range(10):  # Maksimalus 10 žingsnių per epizodą
                action = self.q_learning_agent.choose_action(state)
                next_state = self._generate_random_state()
                
                # Skaičiuoja atlygį
                reward = self._calculate_q_reward(state, action, next_state)
                
                # Išsaugo patirtį
                self.q_learning_agent.remember(state, action, reward, next_state, False)
                
                state = next_state
            
            # Mokymasis
            self.q_learning_agent.replay()
            
            if episode % 100 == 0:
                print(f"Episode {episode}, Epsilon: {self.q_learning_agent.epsilon:.3f}")
        
        print("Q-Learning agentas išmokytas!")
    
    def _generate_random_state(self) -> GameState:
        """Generuoja atsitiktinę būseną"""
        return GameState(
            hand_strength=random.random(),
            position=random.randint(0, 3),
            pot_size=random.randint(100, 2000),
            bet_to_call=random.randint(0, 500),
            stack_size=random.randint(500, 2000),
            opponents_count=random.randint(1, 5),
            board_cards=[],
            round_name=random.choice(['preflop', 'flop', 'turn', 'river'])
        )
    
    def _calculate_q_reward(self, state: GameState, action: int, next_state: GameState) -> float:
        """Skaičiuoja Q-Learning atlygį"""
        action_names = ['fold', 'call', 'raise', 'all_in']
        action_obj = Action(action_names[action], 0, True, 0.0)
        return self.calculate_reward(state, action_obj, next_state)
    
    def predict_action(self, state: GameState, method: str = "neural") -> Tuple[str, float]:
        """Prognozuoja veiksmą"""
        if method == "neural":
            state_vector = self.state_to_vector(state)
            prediction = self.neural_network.predict(state_vector)
            action_index = np.argmax(prediction)
            confidence = np.max(prediction)
            
            action_names = ['fold', 'call', 'raise', 'all_in']
            return action_names[action_index], confidence
        
        elif method == "q_learning":
            action_index = self.q_learning_agent.choose_action(state)
            state_key = self.q_learning_agent.get_state_key(state)
            confidence = self.q_learning_agent.q_table[state_key][action_index]
            
            action_names = ['fold', 'call', 'raise', 'all_in']
            return action_names[action_index], confidence
        
        else:
            return "fold", 0.0
    
    def save_models(self):
        """Išsaugo modelius"""
        # Neuroninis tinklas
        neural_path = os.path.join(self.models_path, "neural_network.pkl")
        self.neural_network.save(neural_path)
        
        # Q-Learning agentas
        q_learning_path = os.path.join(self.models_path, "q_learning_agent.pkl")
        with open(q_learning_path, 'wb') as f:
            pickle.dump(self.q_learning_agent, f)
        
        print("Modeliai išsaugoti!")
    
    def load_models(self):
        """Krauna modelius"""
        try:
            # Neuroninis tinklas
            neural_path = os.path.join(self.models_path, "neural_network.pkl")
            if os.path.exists(neural_path):
                self.neural_network.load(neural_path)
                print("Neuroninis tinklas krautas!")
            
            # Q-Learning agentas
            q_learning_path = os.path.join(self.models_path, "q_learning_agent.pkl")
            if os.path.exists(q_learning_path):
                with open(q_learning_path, 'rb') as f:
                    self.q_learning_agent = pickle.load(f)
                print("Q-Learning agentas krautas!")
        
        except Exception as e:
            print(f"Klaida kraunant modelius: {e}")
    
    def _save_learning_metrics(self, model_name: str, epoch: int, loss: float, 
                             accuracy: float, val_loss: float, val_accuracy: float):
        """Išsaugo mokymosi metrikas"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO learning_metrics (timestamp, model_name, epoch, loss, accuracy, validation_loss, validation_accuracy)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (datetime.now(), model_name, epoch, loss, accuracy, val_loss, val_accuracy))
        
        conn.commit()
        conn.close()
    
    def get_learning_statistics(self) -> Dict:
        """Gauna mokymosi statistikas"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Bendros statistikos
        cursor.execute('''
            SELECT COUNT(*) as total_samples,
                   AVG(reward) as avg_reward,
                   AVG(CASE WHEN success = 1 THEN 1.0 ELSE 0.0 END) as success_rate
            FROM training_data
        ''')
        
        stats = cursor.fetchone()
        
        # Modelio versijos
        cursor.execute('''
            SELECT model_name, MAX(version) as latest_version, MAX(accuracy) as best_accuracy
            FROM model_versions
            GROUP BY model_name
        ''')
        
        models = cursor.fetchall()
        
        conn.close()
        
        return {
            'total_samples': stats[0] or 0,
            'avg_reward': stats[1] or 0,
            'success_rate': stats[2] or 0,
            'models': [
                {
                    'name': row[0],
                    'version': row[1],
                    'accuracy': row[2]
                }
                for row in models
            ]
        }
    
    def start_continuous_learning(self):
        """Pradeda nuolatinį mokymąsi"""
        def learning_loop():
            while self.is_learning:
                if len(self.training_data) >= 100:
                    self.train_neural_network(epochs=10)
                    self.train_q_learning(episodes=100)
                
                time.sleep(60)  # Mokosi kas minutę
        
        self.is_learning = True
        learning_thread = threading.Thread(target=learning_loop)
        learning_thread.daemon = True
        learning_thread.start()
        
        print("Pradėtas nuolatinis mokymasis!")
    
    def stop_continuous_learning(self):
        """Sustabdo nuolatinį mokymąsi"""
        self.is_learning = False
        print("Sustabdytas nuolatinis mokymasis!")

def main():
    """Pagrindinė funkcija"""
    import argparse
    
    parser = argparse.ArgumentParser(description='AI Learning System')
    parser.add_argument('--train', action='store_true', help='Mokina modelius')
    parser.add_argument('--statistics', action='store_true', help='Rodo statistikas')
    parser.add_argument('--continuous', action='store_true', help='Pradeda nuolatinį mokymąsi')
    
    args = parser.parse_args()
    
    ai_system = AdvancedAILearningSystem()
    
    if args.train:
        print("Mokina AI modelius...")
        ai_system.train_neural_network(epochs=50)
        ai_system.train_q_learning(episodes=500)
        ai_system.save_models()
    
    elif args.statistics:
        stats = ai_system.get_learning_statistics()
        print("AI MOKYMOSI STATISTIKOS")
        print("=" * 40)
        print(f"Iš viso mokymosi duomenų: {stats['total_samples']}")
        print(f"Vidutinis atlygis: {stats['avg_reward']:.3f}")
        print(f"Sėkmės procentas: {stats['success_rate']*100:.1f}%")
        print()
        
        for model in stats['models']:
            print(f"{model['name']}: v{model['version']}, tikslumas: {model['accuracy']:.3f}")
    
    elif args.continuous:
        ai_system.start_continuous_learning()
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            ai_system.stop_continuous_learning()
    
    else:
        print("AI Learning System")
        print("Naudojimas:")
        print("  --train      - Mokina modelius")
        print("  --statistics - Rodo statistikas")
        print("  --continuous - Pradeda nuolatinį mokymąsi")

if __name__ == "__main__":
    main()

