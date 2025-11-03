"""
Critical Path Testing for Enhanced AI Study Companion
Tests error handling, logging, and core functionality
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test that all new modules can be imported"""
    print("\n=== Testing Imports ===")
    
    try:
        from src.core import (
            setup_logging, get_logger, PerformanceLogger,
            EdumentorException, DatabaseException, CacheException,
            ResourceNotFoundException, ValidationException,
            register_exception_handlers
        )
        print("✅ Core imports successful")
        
        from src.middleware import RequestLoggingMiddleware, PerformanceMonitoringMiddleware
        print("✅ Middleware imports successful")
        
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False


def test_logging_setup():
    """Test logging configuration"""
    print("\n=== Testing Logging Setup ===")
    
    try:
        from src.core import setup_logging, get_logger
        
        # Test colored format
        setup_logging(log_level="INFO", log_format="colored")
        logger = get_logger("test")
        logger.info("Test colored logging")
        print("✅ Colored logging works")
        
        # Test JSON format
        setup_logging(log_level="INFO", log_format="json")
        logger = get_logger("test_json")
        logger.info("Test JSON logging", extra={"test_field": "test_value"})
        print("✅ JSON logging works")
        
        return True
    except Exception as e:
        print(f"❌ Logging setup failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_custom_exceptions():
    """Test custom exception classes"""
    print("\n=== Testing Custom Exceptions ===")
    
    try:
        from src.core import (
            EdumentorException, DatabaseException, CacheException,
            ResourceNotFoundException, ValidationException
        )
        
        # Test base exception
        exc = EdumentorException("Test error", status_code=500, details={"key": "value"})
        assert exc.message == "Test error"
        assert exc.status_code == 500
        assert exc.details == {"key": "value"}
        print("✅ EdumentorException works")
        
        # Test DatabaseException
        db_exc = DatabaseException("DB error")
        assert db_exc.status_code == 500
        print("✅ DatabaseException works")
        
        # Test ResourceNotFoundException
        not_found = ResourceNotFoundException("User", 123)
        assert not_found.status_code == 404
        assert "123" in not_found.message
        print("✅ ResourceNotFoundException works")
        
        # Test ValidationException
        val_exc = ValidationException("Invalid input")
        assert val_exc.status_code == 400
        print("✅ ValidationException works")
        
        return True
    except Exception as e:
        print(f"❌ Exception test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_performance_logger():
    """Test performance logging context manager"""
    print("\n=== Testing Performance Logger ===")
    
    try:
        from src.core import get_logger, PerformanceLogger
        import time
        
        logger = get_logger("perf_test")
        
        with PerformanceLogger(logger, "test_operation", user_id=123):
            time.sleep(0.1)  # Simulate work
        
        print("✅ PerformanceLogger works")
        return True
    except Exception as e:
        print(f"❌ PerformanceLogger test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_error_response_builder():
    """Test error response builder"""
    print("\n=== Testing Error Response Builder ===")
    
    try:
        from src.core.error_handlers import build_error_response
        
        response = build_error_response(
            status_code=404,
            message="Resource not found",
            details={"resource": "user", "id": 123},
            request_id="test-123"
        )
        
        assert response["error"]["status_code"] == 404
        assert response["error"]["message"] == "Resource not found"
        assert response["error"]["details"]["resource"] == "user"
        assert response["error"]["request_id"] == "test-123"
        assert "timestamp" in response["error"]
        
        print("✅ Error response builder works")
        return True
    except Exception as e:
        print(f"❌ Error response builder test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_main_v2_imports():
    """Test that main_v2 can be imported"""
    print("\n=== Testing Main V2 Imports ===")
    
    try:
        # This will test if all dependencies are correctly imported
        import src.main_v2 as main_v2
        
        assert hasattr(main_v2, 'app')
        assert hasattr(main_v2, 'health_check')
        assert hasattr(main_v2, 'root')
        
        print("✅ Main V2 imports successful")
        print(f"   App title: {main_v2.app.title}")
        print(f"   App version: {main_v2.app.version}")
        
        return True
    except Exception as e:
        print(f"❌ Main V2 import failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all critical path tests"""
    print("=" * 60)
    print("CRITICAL PATH TESTING - AI Study Companion")
    print("=" * 60)
    
    results = {
        "Imports": test_imports(),
        "Logging Setup": test_logging_setup(),
        "Custom Exceptions": test_custom_exceptions(),
        "Performance Logger": test_performance_logger(),
        "Error Response Builder": test_error_response_builder(),
        "Main V2 Imports": test_main_v2_imports(),
    }
    
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 60)
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
