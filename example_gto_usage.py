"""
Example usage of the GTO Analysis System.
"""

import requests
import json

def example_equity_calculation():
    """Example of calculating poker equity."""
    
    # API endpoint
    url = "http://localhost:8000/equity"
    
    # Example scenarios
    scenarios = [
        {
            "name": "Pocket Aces vs Premium Range",
            "hero": "AsAd",
            "villain": "AA,KK,QQ,JJ,TT,AKs,AKo",
            "board": ""
        },
        {
            "name": "Flush Draw vs Top Pair",
            "hero": "9h8h",
            "villain": "AA,KK,QQ,JJ,TT,99,88",
            "board": "AhKh2c"
        },
        {
            "name": "Straight Draw vs Overpair",
            "hero": "6h7h",
            "villain": "AA,KK,QQ",
            "board": "5h8c2s"
        },
        {
            "name": "Set vs Two Pair",
            "hero": "5c5d",
            "villain": "AA,KK,QQ,JJ,TT,99,88,77,66",
            "board": "5hAsKc"
        }
    ]
    
    print("GTO Analysis System - Example Scenarios")
    print("=" * 50)
    
    for scenario in scenarios:
        print(f"\nScenario: {scenario['name']}")
        print(f"Hero: {scenario['hero']}")
        print(f"Villain Range: {scenario['villain']}")
        print(f"Board: {scenario['board'] or 'Pre-flop'}")
        
        try:
            response = requests.post(url, json={
                "hero": scenario["hero"],
                "villain": scenario["villain"],
                "board": scenario["board"]
            })
            
            if response.status_code == 200:
                result = response.json()
                equity_percent = result["equity"] * 100
                print(f"Equity: {equity_percent:.1f}%")
                print(f"Simulations: {result['simulations']:,}")
                print(f"Confidence: {result['confidence']:.1%}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("Error: Could not connect to API. Make sure the server is running.")
            print("Start the server with: python run_gto_api.py")
            break
        except Exception as e:
            print(f"Error: {e}")

def example_api_info():
    """Get API information."""
    try:
        response = requests.get("http://localhost:8000/")
        print("API Information:")
        print(json.dumps(response.json(), indent=2))
        print()
        
        response = requests.get("http://localhost:8000/health")
        print("Health Check:")
        print(json.dumps(response.json(), indent=2))
        print()
        
        response = requests.get("http://localhost:8000/solvers")
        print("Available Solvers:")
        print(json.dumps(response.json(), indent=2))
        
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to API. Make sure the server is running.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print("Starting GTO Analysis System Examples...")
    print("Make sure the API server is running: python run_gto_api.py")
    print()
    
    # Show API info
    example_api_info()
    
    # Run equity calculations
    example_equity_calculation()
