"""
Debug Winamax formato - patikrinti, kokio formato yra handai
"""

import os
import re


def debug_winamax_files():
    """Patikrinti Winamax failų formatą."""
    history_path = r"C:\Users\P-Mac\AppData\Roaming\winamax\documents\accounts\CursedByAces\history"
    
    if not os.path.exists(history_path):
        print(f"❌ Kelias nerastas: {history_path}")
        return
    
    txt_files = [f for f in os.listdir(history_path) if f.endswith('.txt')]
    print(f"📁 Rasta {len(txt_files)} failų")
    
    # Paimti pirmą failą analizei
    if txt_files:
        first_file = txt_files[0]
        filepath = os.path.join(history_path, first_file)
        
        print(f"\n📄 Analizuojamas failas: {first_file}")
        
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            print(f"📏 Failo dydis: {len(content)} simbolių")
            print(f"📄 Eilučių skaičius: {len(content.split(chr(10)))}")
            
            # Rasti pirmas 20 eilučių
            lines = content.split('\n')
            print(f"\n📝 Pirmos 20 eilučių:")
            for i, line in enumerate(lines[:20]):
                if line.strip():
                    print(f"{i+1:2d}: {line.strip()}")
            
            # Ieškoti hand patterns
            print(f"\n🔍 Ieškoma hand patterns:")
            
            # Hand ID
            hand_ids = re.findall(r'Hand[#\s]*(\d+)', content)
            print(f"Hand IDs rasti: {len(hand_ids)}")
            if hand_ids:
                print(f"Pirmi hand IDs: {hand_ids[:5]}")
            
            # Dealt to
            dealt_lines = re.findall(r'Dealt to.*CursedByAces.*', content)
            print(f"'Dealt to CursedByAces' rasta: {len(dealt_lines)}")
            if dealt_lines:
                print(f"Pirmi 'Dealt to': {dealt_lines[:3]}")
            
            # Board
            board_lines = re.findall(r'Board:.*', content)
            print(f"'Board:' rasta: {len(board_lines)}")
            if board_lines:
                print(f"Pirmi 'Board': {board_lines[:3]}")
            
            # Total pot
            pot_lines = re.findall(r'Total pot.*', content)
            print(f"'Total pot' rasta: {len(pot_lines)}")
            if pot_lines:
                print(f"Pirmi 'Total pot': {pot_lines[:3]}")
            
            # CursedByAces actions
            cursed_lines = re.findall(r'CursedByAces.*', content)
            print(f"'CursedByAces' rasta: {len(cursed_lines)}")
            if cursed_lines:
                print(f"Pirmi 'CursedByAces': {cursed_lines[:5]}")
            
            # Ieškoti kortų
            card_patterns = re.findall(r'\[([A-Za-z0-9\s]+)\]', content)
            print(f"Kortų pattern rasti: {len(card_patterns)}")
            if card_patterns:
                print(f"Pirmi kortų patterns: {card_patterns[:10]}")
            
        except Exception as e:
            print(f"❌ Klaida skaitant failą: {e}")


if __name__ == "__main__":
    debug_winamax_files()
