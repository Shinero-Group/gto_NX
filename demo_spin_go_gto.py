"""
Spin & Go GTO Solver - Demo
Demonstrates the complete GTO solver system.
"""

from spin_go_gto import SpinGoSolver, SolverConfig, PlayerPosition, OutputFormat
import time


def demo_basic_solve():
    """Basic demonstration of the GTO solver."""
    print("🃏 Spin & Go GTO Solver Demo")
    print("=" * 50)
    
    # Configure solver
    config = SolverConfig(
        stack_size=2500,      # 25bb
        small_blind=50,       # 0.5bb
        big_blind=100,        # 1bb
        cfr_iterations=50000, # Reasonable number for demo
        verbose=True
    )
    
    print("1. Initializing GTO Solver...")
    solver = SpinGoSolver(config)
    solver.initialize()
    
    print("\n2. Solving for Nash Equilibrium...")
    start_time = time.time()
    strategies = solver.solve()
    end_time = time.time()
    
    print(f"\n✅ Solving completed in {end_time - start_time:.2f} seconds")
    print(f"📊 Generated {len(strategies)} strategy nodes")
    
    # Get solution summary
    summary = solver.get_solution_summary()
    print(f"\n📈 Solution Summary:")
    print(f"   Total nodes: {summary['total_nodes']}")
    print(f"   Iterations: {summary['total_iterations']}")
    print(f"   Final exploitability: {summary['final_exploitability']:.6f}")
    print(f"   Convergence rate: {summary['convergence_rate']:.2%}")
    
    return solver


def demo_custom_ranges():
    """Demonstrate solving with custom ranges."""
    print("\n" + "=" * 50)
    print("🎯 Custom Ranges Demo")
    print("=" * 50)
    
    # Configure solver
    config = SolverConfig(
        stack_size=2500,
        cfr_iterations=25000,
        verbose=True
    )
    
    solver = SpinGoSolver(config)
    solver.initialize()
    
    # Define tight ranges for demonstration
    custom_ranges = {
        "SB": "AA,KK,QQ,JJ,TT,99,88,AKs,AQs,AJs,AKo,AQo",
        "BB": "AA,KK,QQ,JJ,TT,99,88,77,66,AKs,AQs,AJs,ATs,AKo,AQo,AJo",
        "BTN": "22+,A2s+,K2s+,Q5s+,J7s+,T7s+,97s+,87s,76s,65s,54s,A2o+,K8o+,Q9o+,JTo"
    }
    
    print("Solving with custom ranges:")
    for pos, range_str in custom_ranges.items():
        print(f"  {pos}: {range_str}")
    
    print("\nSolving...")
    strategies = solver.solve_with_ranges(custom_ranges)
    
    # Analyze each player's strategy
    print(f"\n📊 Strategy Analysis:")
    for position in PlayerPosition:
        analysis = solver.analyze_strategy(position)
        print(f"\n{position.name}:")
        print(f"  Decision nodes: {analysis['total_nodes']}")
        print(f"  Action frequencies:")
        for action, freq in analysis['overall_actions'].items():
            if freq > 0:
                print(f"    {action}: {freq:.1%}")
    
    return solver


def demo_strategy_queries():
    """Demonstrate strategy queries for specific situations."""
    print("\n" + "=" * 50)
    print("🔍 Strategy Query Demo")
    print("=" * 50)
    
    # Use a pre-solved solver
    config = SolverConfig(cfr_iterations=10000, verbose=False)
    solver = SpinGoSolver(config)
    solver.initialize()
    solver.solve()
    
    # Define interesting situations
    situations = [
        {
            "description": "Small Blind facing Big Blind (preflop)",
            "player": PlayerPosition.SMALL_BLIND,
            "street": "preflop",
            "pot_size": 150,
            "current_bet": 100,
            "board": []
        },
        {
            "description": "Button on high board",
            "player": PlayerPosition.BUTTON,
            "street": "flop",
            "pot_size": 300,
            "current_bet": 200,
            "board": ["As", "Kh", "Qc"]
        },
        {
            "description": "Big Blind on coordinated board",
            "player": PlayerPosition.BIG_BLIND,
            "street": "turn",
            "pot_size": 800,
            "current_bet": 400,
            "board": ["9h", "8c", "7d", "6s"]
        }
    ]
    
    print("Querying strategies for specific situations:\n")
    
    for i, situation in enumerate(situations, 1):
        strategy = solver.get_strategy_for_situation(
            player=situation["player"],
            street=situation["street"],
            pot_size=situation["pot_size"],
            current_bet=situation["current_bet"],
            board=situation["board"]
        )
        
        print(f"{i}. {situation['description']}")
        print(f"   Board: {' '.join(situation['board']) if situation['board'] else 'None'}")
        print(f"   Strategy:")
        for action, probability in strategy.items():
            if probability > 0:
                print(f"     {action}: {probability:.1%}")
        print()


def demo_export_results():
    """Demonstrate exporting results in various formats."""
    print("\n" + "=" * 50)
    print("💾 Export Demo")
    print("=" * 50)
    
    # Solve a small example
    config = SolverConfig(cfr_iterations=5000, verbose=False)
    solver = SpinGoSolver(config)
    solver.initialize()
    solver.solve()
    
    print("Exporting results in multiple formats...")
    
    # Export in all formats
    solver.export_results("output/demo_results", [
        OutputFormat.JSON,
        OutputFormat.CSV,
        OutputFormat.POKERSTOVE,
        OutputFormat.GTO_PLUS
    ])
    
    print("✅ Results exported to output/demo_results/")
    print("Files created:")
    print("  - strategies.json (Complete strategy data)")
    print("  - strategies.csv (Spreadsheet format)")
    print("  - *_strategy.txt (PokerStove format for each player)")
    print("  - strategies_gto_plus.json (GTO+ compatible)")
    print("  - strategy_report.txt (Comprehensive analysis)")


def main():
    """Run the complete demo."""
    try:
        # Basic solve demo
        solver1 = demo_basic_solve()
        
        # Custom ranges demo
        solver2 = demo_custom_ranges()
        
        # Strategy queries demo
        demo_strategy_queries()
        
        # Export demo
        demo_export_results()
        
        print("\n" + "=" * 50)
        print("🎉 Demo completed successfully!")
        print("=" * 50)
        
        print("\nKey Features Demonstrated:")
        print("✅ Basic GTO solving with CFR algorithm")
        print("✅ Custom range support")
        print("✅ Strategy analysis and queries")
        print("✅ Multiple export formats")
        print("✅ Comprehensive reporting")
        
        print("\nNext Steps:")
        print("• Integrate with your poker application")
        print("• Use larger iteration counts for production")
        print("• Customize ranges based on your data")
        print("• Export strategies for further analysis")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
