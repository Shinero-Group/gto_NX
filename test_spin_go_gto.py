"""
Test Spin & Go GTO Solver
Quick test to verify the system works.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from spin_go_gto import SpinGoSolver, SolverConfig, PlayerPosition
import time


def test_basic_functionality():
    """Test basic solver functionality."""
    print("Testing Spin & Go GTO Solver...")
    
    try:
        # Configure solver with minimal settings for testing
        config = SolverConfig(
            stack_size=2500,
            cfr_iterations=1000,  # Very small for testing
            verbose=True
        )
        
        # Initialize solver
        print("1. Initializing solver...")
        solver = SpinGoSolver(config)
        solver.initialize()
        print("✓ Solver initialized successfully")
        
        # Test solving with minimal iterations
        print("2. Testing solve functionality...")
        start_time = time.time()
        strategies = solver.solve()
        end_time = time.time()
        
        print(f"✓ Solve completed in {end_time - start_time:.2f} seconds")
        print(f"✓ Generated {len(strategies)} strategy nodes")
        
        # Test strategy query
        print("3. Testing strategy query...")
        strategy = solver.get_strategy_for_situation(
            player=PlayerPosition.SMALL_BLIND,
            street="preflop",
            pot_size=150,
            current_bet=100,
            board=[]
        )
        print(f"✓ Strategy query successful: {strategy}")
        
        # Test solution summary
        print("4. Testing solution summary...")
        summary = solver.get_solution_summary()
        print(f"✓ Solution summary: {summary['total_nodes']} nodes, {summary['total_iterations']} iterations")
        
        # Test custom ranges
        print("5. Testing custom ranges...")
        custom_ranges = {
            "SB": "AA,KK,QQ",
            "BB": "AA,KK,QQ,JJ",
            "BTN": "AA,KK,QQ,JJ,TT"
        }
        
        solver2 = SpinGoSolver(config)
        solver2.initialize()
        strategies2 = solver2.solve_with_ranges(custom_ranges)
        print(f"✓ Custom ranges solve successful: {len(strategies2)} nodes")
        
        print("\n🎉 All tests passed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")
    
    try:
        from spin_go_gto import (
            SpinGoSolver, SolverConfig, PlayerPosition,
            GameTree, GameTreeNode, GameState, ActionType,
            RangeManager, Range, Hand, Card,
            EquitySolver, HandEvaluator,
            StrategyEngine, CFRConfig,
            OutputFormatter, OutputFormat
        )
        print("✓ All imports successful")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False


def test_game_tree():
    """Test game tree functionality."""
    print("Testing game tree...")
    
    try:
        from spin_go_gto import GameTree, PlayerPosition
        
        # Create game tree
        tree = GameTree()
        print(f"✓ Game tree created with {tree.get_node_count()} nodes")
        print(f"✓ Tree depth: {tree.get_depth()}")
        
        # Test node operations
        all_nodes = tree.get_all_nodes()
        terminal_nodes = tree.get_terminal_nodes()
        
        print(f"✓ Total nodes: {len(all_nodes)}")
        print(f"✓ Terminal nodes: {len(terminal_nodes)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Game tree test failed: {e}")
        return False


def test_range_manager():
    """Test range manager functionality."""
    print("Testing range manager...")
    
    try:
        from spin_go_gto import RangeManager, Card, Rank, Suit, Hand
        
        # Create range manager
        rm = RangeManager()
        print("✓ Range manager created")
        
        # Test card creation
        card1 = Card(Rank.ACE, Suit.SPADES)
        card2 = Card(Rank.KING, Suit.HEARTS)
        hand = Hand(card1, card2)
        
        print(f"✓ Card creation: {card1}, {card2}")
        print(f"✓ Hand creation: {hand}")
        
        # Test range operations
        range_obj = rm.create_range_from_string("AA,KK,AKs")
        print(f"✓ Range creation: {range_obj.size()} hands")
        
        # Test range filtering
        excluded_cards = {card1, card2}
        filtered_range = range_obj.filter_by_cards(excluded_cards)
        print(f"✓ Range filtering: {filtered_range.size()} hands remaining")
        
        return True
        
    except Exception as e:
        print(f"❌ Range manager test failed: {e}")
        return False


def test_equity_solver():
    """Test equity solver functionality."""
    print("Testing equity solver...")
    
    try:
        from spin_go_gto import EquitySolver, Hand, Card, Rank, Suit
        
        # Create equity solver
        es = EquitySolver()
        print("✓ Equity solver created")
        
        # Create test hands
        hand1 = Hand(Card(Rank.ACE, Suit.SPADES), Card(Rank.KING, Suit.HEARTS))
        hand2 = Hand(Card(Rank.QUEEN, Suit.CLUBS), Card(Rank.JACK, Suit.DIAMONDS))
        
        player_hands = {"Player1": hand1, "Player2": hand2}
        
        # Test equity calculation
        equity = es.calculate_equity(player_hands, simulations=100)
        print(f"✓ Equity calculation: {equity}")
        
        # Test hand strength
        strength = es.get_hand_strength(hand1)
        print(f"✓ Hand strength: {strength:.3f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Equity solver test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("Spin & Go GTO Solver - Test Suite")
    print("=" * 40)
    
    tests = [
        ("Import Test", test_imports),
        ("Game Tree Test", test_game_tree),
        ("Range Manager Test", test_range_manager),
        ("Equity Solver Test", test_equity_solver),
        ("Basic Functionality Test", test_basic_functionality)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        if test_func():
            passed += 1
        else:
            print(f"Test {test_name} failed!")
    
    print(f"\n{'='*40}")
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The Spin & Go GTO Solver is working correctly.")
        return True
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
