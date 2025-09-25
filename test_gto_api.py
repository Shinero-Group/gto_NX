"""
Test script for the GTO Analysis API.
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint."""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_equity_calculation():
    """Test equity calculation endpoint."""
    print("Testing equity calculation...")
    
    test_cases = [
        {
            "hero": "AsKh",
            "villain": "AA,KK,QQ",
            "board": "AsKhQc"
        },
        {
            "hero": "2h3h",
            "villain": "AA,KK,QQ,JJ,TT",
            "board": "4h5h6c"
        },
        {
            "hero": "AcAd",
            "villain": "22+",
            "board": "AsKhQc"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"Test case {i}: {test_case}")
        
        try:
            response = requests.post(
                f"{BASE_URL}/equity",
                json=test_case,
                headers={"Content-Type": "application/json"}
            )
            
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                print(f"Equity: {result['equity']:.3f}")
                print(f"Simulations: {result['simulations']}")
                print(f"Confidence: {result['confidence']:.3f}")
            else:
                print(f"Error: {response.text}")
            
        except requests.exceptions.ConnectionError:
            print("Error: Could not connect to API. Make sure the server is running.")
            return False
        
        print()
    
    return True

def test_solvers():
    """Test solver listing."""
    print("Testing solver listing...")
    try:
        response = requests.get(f"{BASE_URL}/solvers")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to API.")
        return False
    print()
    return True

def main():
    """Run all tests."""
    print("GTO Analysis API Test Suite")
    print("=" * 40)
    
    # Wait a moment for server to start
    time.sleep(1)
    
    # Run tests
    if not test_health():
        return
    
    if not test_solvers():
        return
    
    if not test_equity_calculation():
        return
    
    print("All tests completed!")

if __name__ == "__main__":
    main()
