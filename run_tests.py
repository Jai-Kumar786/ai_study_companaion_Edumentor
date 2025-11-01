"""
Test Runner Script
Runs all tests and generates a summary report
"""

import subprocess
import sys
import json
from datetime import datetime

def run_tests():
    """Run pytest and capture results"""
    
    print("=" * 80)
    print("AI Study Companion - Test Suite Execution")
    print("=" * 80)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Run tests with JSON output
    print("Running tests...")
    print("-" * 80)
    
    try:
        # Run pytest with simple output
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short", "--maxfail=5"],
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        
        print("-" * 80)
        print(f"\nTest execution completed with return code: {result.returncode}")
        
        if result.returncode == 0:
            print("✅ ALL TESTS PASSED!")
        else:
            print("❌ SOME TESTS FAILED")
        
        return result.returncode
        
    except subprocess.TimeoutExpired:
        print("❌ Tests timed out after 5 minutes")
        return 1
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return 1

if __name__ == "__main__":
    exit_code = run_tests()
    sys.exit(exit_code)
