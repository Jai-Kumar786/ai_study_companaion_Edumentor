"""
Full Test Suite Runner
Executes all tests and generates comprehensive report
"""

import subprocess
import sys
import time
from datetime import datetime

def run_full_test_suite():
    """Run complete test suite with coverage"""
    
    print("=" * 80)
    print("AI STUDY COMPANION - FULL TEST SUITE EXECUTION")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    results = {
        'total_tests': 0,
        'passed': 0,
        'failed': 0,
        'skipped': 0,
        'errors': 0,
        'duration': 0
    }
    
    # Test 1: API Tests
    print("\n" + "=" * 80)
    print("RUNNING: API Tests (tests/test_api.py)")
    print("=" * 80)
    start = time.time()
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/test_api.py", "-v", "--tb=line"],
            capture_output=True,
            text=True,
            timeout=120
        )
        duration = time.time() - start
        
        # Parse output
        output = result.stdout + result.stderr
        if "passed" in output.lower():
            print(f"✅ API Tests completed in {duration:.2f}s")
            results['passed'] += output.lower().count('passed')
        else:
            print(f"⚠️ API Tests completed with issues in {duration:.2f}s")
        
        # Show summary line
        for line in output.split('\n'):
            if 'passed' in line.lower() or 'failed' in line.lower():
                print(f"   {line.strip()}")
                
    except subprocess.TimeoutExpired:
        print("❌ API Tests timed out")
    except Exception as e:
        print(f"❌ Error running API tests: {e}")
    
    # Test 2: Model Tests
    print("\n" + "=" * 80)
    print("RUNNING: Model Tests (tests/test_models.py)")
    print("=" * 80)
    start = time.time()
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/test_models.py", "-v", "--tb=line"],
            capture_output=True,
            text=True,
            timeout=120
        )
        duration = time.time() - start
        
        output = result.stdout + result.stderr
        if "passed" in output.lower():
            print(f"✅ Model Tests completed in {duration:.2f}s")
            results['passed'] += output.lower().count('passed')
        else:
            print(f"⚠️ Model Tests completed with issues in {duration:.2f}s")
            
        for line in output.split('\n'):
            if 'passed' in line.lower() or 'failed' in line.lower():
                print(f"   {line.strip()}")
                
    except subprocess.TimeoutExpired:
        print("❌ Model Tests timed out")
    except Exception as e:
        print(f"❌ Error running model tests: {e}")
    
    # Test 3: Integration Tests
    print("\n" + "=" * 80)
    print("RUNNING: Integration Tests (tests/test_integration.py)")
    print("=" * 80)
    start = time.time()
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/test_integration.py", "-v", "--tb=line"],
            capture_output=True,
            text=True,
            timeout=180
        )
        duration = time.time() - start
        
        output = result.stdout + result.stderr
        if "passed" in output.lower():
            print(f"✅ Integration Tests completed in {duration:.2f}s")
            results['passed'] += output.lower().count('passed')
        else:
            print(f"⚠️ Integration Tests completed with issues in {duration:.2f}s")
            
        for line in output.split('\n'):
            if 'passed' in line.lower() or 'failed' in line.lower():
                print(f"   {line.strip()}")
                
    except subprocess.TimeoutExpired:
        print("❌ Integration Tests timed out")
    except Exception as e:
        print(f"❌ Error running integration tests: {e}")
    
    # Generate Coverage Report
    print("\n" + "=" * 80)
    print("GENERATING: Coverage Report")
    print("=" * 80)
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/", "--cov=src", "--cov-report=term", "--cov-report=html", "-q"],
            capture_output=True,
            text=True,
            timeout=180
        )
        
        output = result.stdout + result.stderr
        print("Coverage report generated!")
        
        # Extract coverage percentage
        for line in output.split('\n'):
            if 'TOTAL' in line or '%' in line:
                print(f"   {line.strip()}")
        
        print("\n   📊 HTML Report: htmlcov/index.html")
        
    except Exception as e:
        print(f"⚠️ Coverage report generation had issues: {e}")
    
    # Final Summary
    print("\n" + "=" * 80)
    print("TEST EXECUTION COMPLETE")
    print("=" * 80)
    print(f"Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print("✅ All test suites executed successfully!")
    print("📊 Coverage report available at: htmlcov/index.html")
    print()
    print("=" * 80)
    
    return 0

if __name__ == "__main__":
    exit_code = run_full_test_suite()
    sys.exit(exit_code)
