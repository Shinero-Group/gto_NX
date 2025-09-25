#!/usr/bin/env python3
"""
Test runner for Spin & Go Bot Simulator.

This script runs all tests and provides a summary of results.
"""

import subprocess
import sys
from pathlib import Path


def run_tests():
    """Run all tests and display results."""
    print("=" * 60)
    print("SPIN & GO BOT SIMULATOR - TEST RUNNER")
    print("=" * 60)
    print()
    
    # Check if pytest is available
    try:
        import pytest
    except ImportError:
        print("Error: pytest is not installed. Please install it with:")
        print("pip install pytest pytest-cov")
        return False
    
    # Run tests
    print("Running tests...")
    print()
    
    try:
        # Run tests with coverage
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            "tests/", 
            "--cov=spingo", 
            "--cov-report=term-missing",
            "--cov-report=html:htmlcov",
            "-v"
        ], capture_output=True, text=True)
        
        # Print output
        print(result.stdout)
        if result.stderr:
            print("STDERR:")
            print(result.stderr)
        
        # Check result
        if result.returncode == 0:
            print("=" * 60)
            print("ALL TESTS PASSED! ✅")
            print("=" * 60)
            print()
            print("Coverage report generated in 'htmlcov/index.html'")
            return True
        else:
            print("=" * 60)
            print("SOME TESTS FAILED! ❌")
            print("=" * 60)
            return False
            
    except Exception as e:
        print(f"Error running tests: {e}")
        return False


def run_specific_test(test_file: str):
    """Run a specific test file."""
    print(f"Running {test_file}...")
    print()
    
    try:
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            test_file, 
            "-v"
        ], capture_output=True, text=True)
        
        print(result.stdout)
        if result.stderr:
            print("STDERR:")
            print(result.stderr)
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"Error running test: {e}")
        return False


def main():
    """Main function."""
    if len(sys.argv) > 1:
        # Run specific test
        test_file = sys.argv[1]
        if not Path(test_file).exists():
            print(f"Error: Test file {test_file} not found")
            return
        
        success = run_specific_test(test_file)
        if success:
            print("Test passed! ✅")
        else:
            print("Test failed! ❌")
    else:
        # Run all tests
        success = run_tests()
        if success:
            print("All tests passed! ✅")
            sys.exit(0)
        else:
            print("Some tests failed! ❌")
            sys.exit(1)


if __name__ == "__main__":
    main()
