"""
Simple test runner for repository tests
"""

import sys
import pytest

if __name__ == "__main__":
    # Run tests with verbose output
    exit_code = pytest.main([
        "tests/test_repositories.py",
        "-v",
        "--tb=short",
        "-s"
    ])
    
    sys.exit(exit_code)
