"""
Test Spin & Go GTO Solver su tikrais Winamax handais
Nuskaito jūsų handų istoriją ir mokosi iš jų.
"""

import os
import sys
import time
from pathlib import Path
from spin_go_gto import SpinGoSolver, SolverConfig, PlayerPosition
from collections import defaultdict
import re


class RealHandAnalyzer:
    """Analizuoja tikrus handus iš Winamax istorijos."""
    
    def __init__(self):
        self.hands = []
        self.position_stats = defaultdict(lambda: defaultdict(int))
        self.action_stats = defaultdict(lambda: defaultdict(int))
        self.board_stats = defaultdict(int)
        self.win_stats = defaultdict(int)
        
    def load_winamax_hands(self, history_path):
        """Nuskaito handus iš Winamax istorijos."""
        print(f"🔍 Nuskaitoma Winamax istorija iš: {history_path}")
        
        if not os.path.exists(history_path):
            print(f"❌ Kelias nerastas: {history_path}")
            return False
        
        # Rasti visus .txt failus
        txt_files = [f for f in os.listdir(history_path) if f.endswith('.txt')]
        
        if not txt_files:
            print("❌ Nerasta .txt failų")
            return False
        
        print(f"📁 Rasta {len(txt_files)} failų")
        
        total_hands = 0
        parsed_hands = 0
        
        for txt_file in txt_files:
            filepath = os.path.join(history_path, txt_file)
            print(f"📄 Analizuojamas: {txt_file}")
            
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # Parse handus
                hands_in_file = self._parse_winamax_content(content)
                total_hands += len(hands_in_file)
                
                for hand in hands_in_file:
                    if self._is_valid_hand(hand):
                        self.hands.append(hand)
                        parsed_hands += 1
                        
                        # Analizuoti statistika
                        self._analyze_hand(hand)
                
                print(f"  ✅ Nuskaityta {len(hands_in_file)} handų, {len([h for h in hands_in_file if self._is_valid_hand(h)])} validių")
                
            except Exception as e:
                print(f"  ❌ Klaida skaitant {txt_file}: {e}")
                continue
        
        print(f"\n📊 Iš viso nuskaityta:")
        print(f"  - Visi handai: {total_hands}")
        print(f"  - Validūs handai: {parsed_hands}")
        print(f"  - Analizuoti handai: {len(self.hands)}")
        
        return len(self.hands) > 0
    
    def _parse_winamax_content(self, content):
        """Parse Winamax failo turinį."""
        hands = []
        lines = content.split('\n')
        
        current_hand = None
        in_hand = False
        
        for line in lines:
            line = line.strip()
            
            if not line:
                continue
            
            # Hand pradžia
            if "HandId:" in line and "Holdem no limit" in line:
                if current_hand:
                    hands.append(current_hand)
                
                # Ištraukti hand ID
                hand_id_match = re.search(r'HandId: #(\d+-\d+-\d+)', line)
                hand_id = hand_id_match.group(1) if hand_id_match else f"hand_{len(hands)}"
                
                current_hand = {
                    'hand_id': hand_id,
                    'hero_cards': '',
                    'villain_cards': [],
                    'board': '',
                    'pot_size': 0,
                    'hero_action': '',
                    'villain_actions': [],
                    'street': 'preflop',
                    'result': 'unknown',
                    'position': 'unknown'
                }
                in_hand = True
                continue
            
            if not in_hand or not current_hand:
                continue
            
            # Hero kortos
            if "Dealt to CursedByAces" in line and "[" in line and "]" in line:
                cards_match = re.search(r'\[([^\]]+)\]', line)
                if cards_match:
                    current_hand['hero_cards'] = cards_match.group(1).strip()
            
            # Nustatyti poziciją iš table info - 5 pozicijos be ICM skaičiavimo
            elif "Seat" in line and "CursedByAces" in line:
                if "small blind" in line.lower():
                    current_hand['position'] = 'SB'
                elif "big blind" in line.lower():
                    current_hand['position'] = 'BB'
                elif "button" in line.lower():
                    current_hand['position'] = 'BTN'
            
            # Nustatyti poziciją pagal seat numerį - 5 pozicijos be ICM
            elif "Seat" in line and "CursedByAces" in line:
                # Seat numeris nustato poziciją (be ICM skaičiavimo)
                seat_match = re.search(r'Seat (\d+): CursedByAces', line)
                if seat_match:
                    seat_num = int(seat_match.group(1))
                    # 5 pozicijos: UTG, MP, CO, BTN, SB (be ICM)
                    if seat_num == 1:
                        current_hand['position'] = 'UTG'  # Under The Gun
                    elif seat_num == 2:
                        current_hand['position'] = 'MP'   # Middle Position
                    elif seat_num == 3:
                        current_hand['position'] = 'CO'   # Cutoff
                    elif seat_num == 4:
                        current_hand['position'] = 'BTN'  # Button
                    elif seat_num == 5:
                        current_hand['position'] = 'SB'   # Small Blind
            
            # Nustatyti poziciją iš button info
            elif "is the button" in line and "CursedByAces" in line:
                current_hand['position'] = 'BTN'
            
            # Nustatyti poziciją iš button info (alternatyvus formatas)
            elif "Seat #" in line and "is the button" in line:
                button_seat_match = re.search(r'Seat #(\d+) is the button', line)
                if button_seat_match:
                    button_seat = int(button_seat_match.group(1))
                    # Jei CursedByAces yra button seat, nustatyti poziciją
                    if current_hand and f"Seat {button_seat}: CursedByAces" in content:
                        current_hand['position'] = 'BTN'
            
            # Board kortos
            elif "Board:" in line and "[" in line and "]" in line:
                board_match = re.search(r'Board: \[([^\]]*)\]', line)
                if board_match:
                    current_hand['board'] = board_match.group(1).strip()
            
            # Pot dydis
            elif "Total pot" in line:
                pot_match = re.search(r'Total pot (\d+)', line)
                if pot_match:
                    current_hand['pot_size'] = int(pot_match.group(1))
            
            # Hero veiksmai
            elif "CursedByAces" in line:
                if "folds" in line:
                    current_hand['hero_action'] = 'fold'
                elif "calls" in line:
                    current_hand['hero_action'] = 'call'
                elif "raises" in line:
                    current_hand['hero_action'] = 'raise'
                elif "bets" in line:
                    current_hand['hero_action'] = 'bet'
                elif "checks" in line:
                    current_hand['hero_action'] = 'check'
            
            # Rezultatas
            elif "wins" in line and "CursedByAces" in line:
                current_hand['result'] = 'win'
            elif "shows" in line and "CursedByAces" in line:
                current_hand['result'] = 'show'
        
        # Pridėti paskutinį hand
        if current_hand:
            hands.append(current_hand)
        
        return hands
    
    def _is_valid_hand(self, hand):
        """Patikrinti ar hand yra validus analizei - 5 pozicijos be ICM."""
        return (hand.get('hero_cards') and 
                hand.get('position') in ['UTG', 'MP', 'CO', 'BTN', 'SB'] and
                hand.get('hero_action') and
                hand.get('pot_size', 0) > 0)
    
    def _analyze_hand(self, hand):
        """Analizuoti hand statistikas."""
        pos = hand['position']
        action = hand['hero_action']
        result = hand['result']
        board = hand['board']
        
        # Pozicijos statistikos
        self.position_stats[pos]['total'] += 1
        self.position_stats[pos][action] += 1
        
        # Veiksmo statistikos
        self.action_stats[action]['total'] += 1
        self.action_stats[action][result] += 1
        
        # Board statistikos
        if board:
            self.board_stats[board] += 1
        
        # Win statistikos
        self.win_stats[result] += 1
    
    def print_statistics(self):
        """Išspausdinti handų statistikas."""
        print(f"\n📊 HANDŲ ANALIZĖ")
        print("=" * 50)
        
        print(f"\n🎯 Pozicijų statistikos (5 pozicijos be ICM):")
        for pos in ['UTG', 'MP', 'CO', 'BTN', 'SB']:
            if pos in self.position_stats:
                stats = self.position_stats[pos]
                total = stats['total']
                print(f"\n{pos}:")
                for action in ['fold', 'call', 'raise', 'bet', 'check']:
                    if action in stats:
                        count = stats[action]
                        pct = (count / total) * 100 if total > 0 else 0
                        print(f"  {action}: {count} ({pct:.1f}%)")
        
        print(f"\n⚡ Veiksmo statistikos:")
        for action in ['fold', 'call', 'raise', 'bet', 'check']:
            if action in self.action_stats:
                stats = self.action_stats[action]
                total = stats['total']
                print(f"\n{action}:")
                for result in ['win', 'show', 'unknown']:
                    if result in stats:
                        count = stats[result]
                        pct = (count / total) * 100 if total > 0 else 0
                        print(f"  {result}: {count} ({pct:.1f}%)")
        
        print(f"\n🏆 Rezultatų statistikos:")
        total_hands = sum(self.win_stats.values())
        for result, count in self.win_stats.items():
            pct = (count / total_hands) * 100 if total_hands > 0 else 0
            print(f"  {result}: {count} ({pct:.1f}%)")
    
    def extract_ranges(self):
        """Ištraukti ranges iš handų."""
        print(f"\n🎯 RANGE'IŲ IŠTRAUKIMAS")
        print("=" * 50)
        
        ranges = {
            'UTG': {'fold': [], 'call': [], 'raise': [], 'bet': []},
            'MP': {'fold': [], 'call': [], 'raise': [], 'bet': []},
            'CO': {'fold': [], 'call': [], 'raise': [], 'bet': []},
            'BTN': {'fold': [], 'call': [], 'raise': [], 'bet': []},
            'SB': {'fold': [], 'call': [], 'raise': [], 'bet': []}
        }
        
        for hand in self.hands:
            pos = hand['position']
            action = hand['hero_action']
            cards = hand['hero_cards']
            
            if pos in ranges and action in ranges[pos]:
                ranges[pos][action].append(cards)
        
        # Išspausdinti ranges - 5 pozicijos be ICM
        for pos in ['UTG', 'MP', 'CO', 'BTN', 'SB']:
            print(f"\n{pos} Ranges:")
            for action in ['fold', 'call', 'raise', 'bet']:
                cards = ranges[pos][action]
                if cards:
                    print(f"  {action}: {len(cards)} handų")
                    # Rodyti pirmus 10 handų
                    for card in cards[:10]:
                        print(f"    {card}")
                    if len(cards) > 10:
                        print(f"    ... ir dar {len(cards) - 10} handų")
        
        return ranges
    
    def create_gto_ranges(self):
        """Sukurti GTO ranges remiantis handų analize."""
        print(f"\n🧠 GTO RANGE'IŲ KŪRIMAS")
        print("=" * 50)
        
        ranges = {}
        
        for pos in ['UTG', 'MP', 'CO', 'BTN', 'SB']:
            if pos not in self.position_stats:
                continue
            
            stats = self.position_stats[pos]
            total = stats['total']
            
            # Apskaičiuoti action frequencies
            fold_pct = stats.get('fold', 0) / total if total > 0 else 0
            call_pct = stats.get('call', 0) / total if total > 0 else 0
            raise_pct = stats.get('raise', 0) / total if total > 0 else 0
            bet_pct = stats.get('bet', 0) / total if total > 0 else 0
            
            print(f"\n{pos} Action frequencies:")
            print(f"  Fold: {fold_pct:.1%}")
            print(f"  Call: {call_pct:.1%}")
            print(f"  Raise: {raise_pct:.1%}")
            print(f"  Bet: {bet_pct:.1%}")
            
            # Sukurti range string
            range_parts = []
            
            # Pridėti premium hands (visada raise)
            if raise_pct > 0.1:
                range_parts.append("AA,KK,QQ,JJ,TT,99")
            
            # Pridėti strong hands (call/raise)
            if call_pct > 0.2 or raise_pct > 0.1:
                range_parts.append("AKs,AQs,AJs,ATs,AKo,AQo")
            
            # Pridėti medium hands (call)
            if call_pct > 0.3:
                range_parts.append("88,77,66,55,44,33,22")
                range_parts.append("A9s,A8s,A7s,A6s,A5s,A4s,A3s,A2s")
                range_parts.append("K9s,K8s,K7s,K6s,K5s,K4s,K3s,K2s")
                range_parts.append("Q9s,Q8s,Q7s,Q6s,Q5s,Q4s,Q3s,Q2s")
            
            # Pridėti speculative hands (call)
            if call_pct > 0.4:
                range_parts.append("J9s,J8s,J7s,J6s,J5s,J4s,J3s,J2s")
                range_parts.append("T8s,T7s,T6s,T5s,T4s,T3s,T2s")
                range_parts.append("97s,96s,95s,94s,93s,92s")
                range_parts.append("86s,85s,84s,83s,82s")
                range_parts.append("75s,74s,73s,72s")
                range_parts.append("64s,63s,62s")
                range_parts.append("53s,52s")
                range_parts.append("43s,42s")
                range_parts.append("32s")
            
            ranges[pos] = ",".join(range_parts) if range_parts else "22+,A2s+,K2s+,Q2s+,J2s+,T2s+,92s+,82s+,72s+,62s+,52s+,42s+,32s"
        
        return ranges


def test_with_real_hands():
    """Testas su tikrais handais."""
    print("🃏 SPIN & GO GTO SOLVER - TESTAS SU TIKRAIS HANDAS")
    print("=" * 60)
    
    # 1. Nuskaiti handus
    analyzer = RealHandAnalyzer()
    
    history_path = r"C:\Users\P-Mac\AppData\Roaming\winamax\documents\accounts\CursedByAces\history"
    
    if not analyzer.load_winamax_hands(history_path):
        print("❌ Nepavyko nuskaityti handų")
        return
    
    # 2. Analizuoti statistikas
    analyzer.print_statistics()
    
    # 3. Ištraukti ranges
    ranges = analyzer.extract_ranges()
    
    # 4. Sukurti GTO ranges
    gto_ranges = analyzer.create_gto_ranges()
    
    # 5. Testuoti su GTO solver
    print(f"\n🤖 GTO SOLVER TESTAS")
    print("=" * 50)
    
    # Konfigūruoti solver
    config = SolverConfig(
        stack_size=2500,
        cfr_iterations=50000,  # Vidutinis skaičius
        verbose=True
    )
    
    solver = SpinGoSolver(config)
    solver.initialize()
    
    print(f"\n📊 Sprendžiama su ištrauktais ranges:")
    for pos, range_str in gto_ranges.items():
        print(f"  {pos}: {range_str[:50]}..." if len(range_str) > 50 else f"  {pos}: {range_str}")
    
    # Spręsti su ištrauktais ranges
    start_time = time.time()
    strategies = solver.solve_with_ranges(gto_ranges)
    end_time = time.time()
    
    print(f"\n✅ GTO sprendimas baigtas per {end_time - start_time:.2f} sekundžių")
    
    # Analizuoti rezultatus
    print(f"\n📈 REZULTATŲ ANALIZĖ")
    print("=" * 50)
    
    summary = solver.get_solution_summary()
    print(f"Total nodes: {summary['total_nodes']}")
    print(f"Iterations: {summary['total_iterations']}")
    print(f"Final exploitability: {summary['final_exploitability']:.6f}")
    
    # Palyginti su realiais handais
    print(f"\n🔄 PALYGINIMAS SU TIKRAIS HANDAS")
    print("=" * 50)
    
    for position in PlayerPosition:
        analysis = solver.analyze_strategy(position)
        pos_name = position.name
        
        if pos_name in analyzer.position_stats:
            real_stats = analyzer.position_stats[pos_name]
            gto_analysis = analysis
            
            print(f"\n{pos_name}:")
            print(f"  Tikri handai: {real_stats['total']}")
            print(f"  GTO nodes: {gto_analysis['total_nodes']}")
            
            # Palyginti action frequencies
            print(f"  Action palyginimas:")
            for action in ['fold', 'call', 'raise']:
                real_pct = real_stats.get(action, 0) / real_stats['total'] if real_stats['total'] > 0 else 0
                gto_pct = gto_analysis['overall_actions'].get(action, 0)
                diff = abs(real_pct - gto_pct)
                
                print(f"    {action}:")
                print(f"      Tikri: {real_pct:.1%}")
                print(f"      GTO:   {gto_pct:.1%}")
                print(f"      Skirtumas: {diff:.1%}")
    
    # Eksportuoti rezultatus
    print(f"\n💾 EKSPORTUOJAMI REZULTATAI")
    print("=" * 50)
    
    solver.export_results("output/real_hands_analysis", [
        "JSON", "CSV", "POKERSTOVE"
    ])
    
    print("✅ Rezultatai eksportuoti į output/real_hands_analysis/")
    
    print(f"\n🎉 TESTAS BAIGTAS SĖKMINGAI!")
    print("=" * 60)


if __name__ == "__main__":
    test_with_real_hands()
