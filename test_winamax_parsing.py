"""
Test Winamax parsing su tikru failu.
"""

import os

def test_winamax_file():
    """Testuoti Winamax failo parsing."""
    history_path = r"C:\Users\P-Mac\AppData\Roaming\winamax\documents\accounts\CursedByAces\history"
    
    if not os.path.exists(history_path):
        print(f"Path not found: {history_path}")
        return
    
    # Rasti pirmą .txt failą
    txt_files = [f for f in os.listdir(history_path) if f.endswith('.txt')]
    
    if not txt_files:
        print("No .txt files found")
        return
    
    # Testuoti su pirmu failu
    test_file = txt_files[0]
    filepath = os.path.join(history_path, test_file)
    
    print(f"Testing file: {test_file}")
    
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        print(f"File size: {len(content)} characters")
        print(f"First 1000 characters:")
        print("-" * 50)
        print(content[:1000])
        print("-" * 50)
        
        # Ieškoti hand pradžios
        lines = content.split('\n')
        hand_lines = [line for line in lines if 'Hand' in line or 'hand' in line]
        
        print(f"\nFound {len(hand_lines)} potential hand lines:")
        for i, line in enumerate(hand_lines[:10]):  # Pirmi 10
            print(f"{i+1}: {line.strip()}")
        
        # Ieškoti kortų
        card_lines = [line for line in lines if '[' in line and ']' in line]
        print(f"\nFound {len(card_lines)} potential card lines:")
        for i, line in enumerate(card_lines[:10]):  # Pirmi 10
            print(f"{i+1}: {line.strip()}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_winamax_file()
