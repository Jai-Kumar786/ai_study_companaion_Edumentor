"""
Critical Path API Testing Script
Tests the most important endpoints to verify basic functionality
"""

import requests
import json
import sys
from datetime import datetime

# API base URL
BASE_URL = "http://localhost:8000"
API_V2_URL = f"{BASE_URL}/api/v2"

# Test results tracking
tests_passed = 0
tests_failed = 0
test_results = []


def log_test(test_name, passed, details=""):
    """Log test result"""
    global tests_passed, tests_failed
    
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} - {test_name}")
    if details:
        print(f"   Details: {details}")
    
    test_results.append({
        "test": test_name,
        "passed": passed,
        "details": details
    })
    
    if passed:
        tests_passed += 1
    else:
        tests_failed += 1


def test_health_check():
    """Test health check endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        passed = response.status_code == 200 and response.json().get("status") in ["healthy", "degraded"]
        log_test("Health Check", passed, f"Status: {response.status_code}")
        return passed
    except Exception as e:
        log_test("Health Check", False, str(e))
        return False


def test_api_info():
    """Test API info endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/info", timeout=5)
        passed = response.status_code == 200
        log_test("API Info", passed, f"Status: {response.status_code}")
        return passed
    except Exception as e:
        log_test("API Info", False, str(e))
        return False


def test_create_user():
    """Test user creation"""
    try:
        user_data = {
            "username": f"testuser_{datetime.now().timestamp()}",
            "email": f"test_{datetime.now().timestamp()}@example.com",
            "password": "TestPassword123!",
            "full_name": "Test User"
        }
        
        response = requests.post(
            f"{API_V2_URL}/users/",
            json=user_data,
            timeout=10
        )
        
        passed = response.status_code == 201
        user_id = response.json().get("id") if passed else None
        
        log_test(
            "Create User",
            passed,
            f"Status: {response.status_code}, User ID: {user_id}"
        )
        
        return user_id if passed else None
    except Exception as e:
        log_test("Create User", False, str(e))
        return None


def test_get_user(user_id):
    """Test get user by ID"""
    try:
        response = requests.get(
            f"{API_V2_URL}/users/{user_id}",
            timeout=5
        )
        
        passed = response.status_code == 200
        log_test(
            "Get User",
            passed,
            f"Status: {response.status_code}"
        )
        
        return passed
    except Exception as e:
        log_test("Get User", False, str(e))
        return False


def test_authenticate_user(username, password):
    """Test user authentication"""
    try:
        response = requests.post(
            f"{API_V2_URL}/users/authenticate",
            params={"username": username, "password": password},
            timeout=5
        )
        
        passed = response.status_code == 200 and response.json().get("authenticated") == True
        log_test(
            "Authenticate User",
            passed,
            f"Status: {response.status_code}"
        )
        
        return passed
    except Exception as e:
        log_test("Authenticate User", False, str(e))
        return False


def test_create_session(user_id):
    """Test session creation"""
    try:
        session_data = {
            "session_id": f"session_{datetime.now().timestamp()}",
            "duration_minutes": 45,
            "topics_covered": ["python", "algorithms", "data_structures"],
            "performance_score": 0.85
        }
        
        response = requests.post(
            f"{API_V2_URL}/sessions/",
            params={"user_id": user_id},
            json=session_data,
            timeout=10
        )
        
        passed = response.status_code == 201
        session_id = response.json().get("id") if passed else None
        
        log_test(
            "Create Session",
            passed,
            f"Status: {response.status_code}, Session ID: {session_id}"
        )
        
        return session_id if passed else None
    except Exception as e:
        log_test("Create Session", False, str(e))
        return None


def test_get_user_sessions(user_id):
    """Test get user sessions"""
    try:
        response = requests.get(
            f"{API_V2_URL}/sessions/user/{user_id}",
            timeout=5
        )
        
        passed = response.status_code == 200
        log_test(
            "Get User Sessions",
            passed,
            f"Status: {response.status_code}"
        )
        
        return passed
    except Exception as e:
        log_test("Get User Sessions", False, str(e))
        return False


def test_create_analytics(user_id):
    """Test analytics creation"""
    try:
        response = requests.post(
            f"{API_V2_URL}/analytics/user/{user_id}",
            timeout=10
        )
        
        # 201 for new creation, 400 if already exists (which is fine)
        passed = response.status_code in [201, 400]
        log_test(
            "Create Analytics",
            passed,
            f"Status: {response.status_code}"
        )
        
        return passed
    except Exception as e:
        log_test("Create Analytics", False, str(e))
        return False


def test_get_analytics(user_id):
    """Test get user analytics"""
    try:
        response = requests.get(
            f"{API_V2_URL}/analytics/user/{user_id}",
            timeout=5
        )
        
        passed = response.status_code == 200
        log_test(
            "Get Analytics",
            passed,
            f"Status: {response.status_code}"
        )
        
        return passed
    except Exception as e:
        log_test("Get Analytics", False, str(e))
        return False


def test_update_session_metrics(user_id):
    """Test update session metrics in analytics"""
    try:
        response = requests.post(
            f"{API_V2_URL}/analytics/user/{user_id}/session-metrics",
            params={"session_duration": 45, "accuracy": 0.85},
            timeout=5
        )
        
        passed = response.status_code == 200
        log_test(
            "Update Session Metrics",
            passed,
            f"Status: {response.status_code}"
        )
        
        return passed
    except Exception as e:
        log_test("Update Session Metrics", False, str(e))
        return False


def test_create_question(session_id):
    """Test question creation"""
    try:
        question_data = {
            "question_text": "What is the time complexity of binary search?",
            "question_type": "multiple_choice",
            "difficulty": "medium",
            "correct_answer": "O(log n)",
            "options": ["O(n)", "O(log n)", "O(n^2)", "O(1)"]
        }
        
        response = requests.post(
            f"{API_V2_URL}/questions/",
            params={"session_id": session_id},
            json=question_data,
            timeout=10
        )
        
        passed = response.status_code == 201
        question_id = response.json().get("id") if passed else None
        
        log_test(
            "Create Question",
            passed,
            f"Status: {response.status_code}, Question ID: {question_id}"
        )
        
        return question_id if passed else None
    except Exception as e:
        log_test("Create Question", False, str(e))
        return None


def test_record_answer(question_id):
    """Test recording answer to question"""
    try:
        response = requests.post(
            f"{API_V2_URL}/questions/{question_id}/answer",
            params={"user_answer": "O(log n)", "time_taken_seconds": 30},
            timeout=5
        )
        
        passed = response.status_code == 200
        log_test(
            "Record Answer",
            passed,
            f"Status: {response.status_code}"
        )
        
        return passed
    except Exception as e:
        log_test("Record Answer", False, str(e))
        return False


def test_create_content(user_id):
    """Test content creation"""
    try:
        content_data = {
            "user_id": user_id,
            "title": "Introduction to Algorithms",
            "content_text": "This is a comprehensive guide to algorithms and data structures.",
            "content_type": "text",
            "tags": ["algorithms", "computer_science", "education"]
        }
        
        response = requests.post(
            f"{API_V2_URL}/content/",
            params={"user_id": user_id},
            json=content_data,
            timeout=10
        )
        
        passed = response.status_code == 201
        content_id = response.json().get("id") if passed else None
        
        log_test(
            "Create Content",
            passed,
            f"Status: {response.status_code}, Content ID: {content_id}"
        )
        
        return content_id if passed else None
    except Exception as e:
        log_test("Create Content", False, str(e))
        return None


def test_create_interaction(user_id, content_id):
    """Test interaction tracking"""
    try:
        interaction_data = {
            "user_id": user_id,
            "interaction_type": "view",
            "content_id": content_id,
            "interaction_data": {"duration_seconds": 120, "scroll_depth": 0.75}
        }
        
        response = requests.post(
            f"{API_V2_URL}/interactions/",
            params={"user_id": user_id},
            json=interaction_data,
            timeout=10
        )
        
        passed = response.status_code == 201
        log_test(
            "Create Interaction",
            passed,
            f"Status: {response.status_code}"
        )
        
        return passed
    except Exception as e:
        log_test("Create Interaction", False, str(e))
        return False


def run_critical_path_tests():
    """Run all critical path tests"""
    print("=" * 60)
    print("🧪 CRITICAL PATH API TESTING")
    print("=" * 60)
    print()
    
    # Test 1: Health and Info
    print("📋 Phase 1: Basic Endpoints")
    print("-" * 60)
    if not test_health_check():
        print("\n⚠️  Health check failed! API may not be running.")
        print("   Start the API with: uvicorn src.main_v2:app --reload")
        return
    
    test_api_info()
    print()
    
    # Test 2: User Management
    print("👤 Phase 2: User Management")
    print("-" * 60)
    user_id = test_create_user()
    if not user_id:
        print("\n⚠️  User creation failed! Cannot proceed with remaining tests.")
        return
    
    test_get_user(user_id)
    # Note: Authentication test would need the actual username/password
    print()
    
    # Test 3: Session Management
    print("📚 Phase 3: Session Management")
    print("-" * 60)
    session_id = test_create_session(user_id)
    if session_id:
        test_get_user_sessions(user_id)
    print()
    
    # Test 4: Analytics
    print("📊 Phase 4: Analytics")
    print("-" * 60)
    test_create_analytics(user_id)
    test_get_analytics(user_id)
    test_update_session_metrics(user_id)
    print()
    
    # Test 5: Questions
    if session_id:
        print("❓ Phase 5: Question Management")
        print("-" * 60)
        question_id = test_create_question(session_id)
        if question_id:
            test_record_answer(question_id)
        print()
    
    # Test 6: Content
    print("📄 Phase 6: Content Management")
    print("-" * 60)
    content_id = test_create_content(user_id)
    print()
    
    # Test 7: Interactions
    if content_id:
        print("🔄 Phase 7: Interaction Tracking")
        print("-" * 60)
        test_create_interaction(user_id, content_id)
        print()
    
    # Summary
    print("=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"✅ Tests Passed: {tests_passed}")
    print(f"❌ Tests Failed: {tests_failed}")
    print(f"📈 Success Rate: {(tests_passed / (tests_passed + tests_failed) * 100):.1f}%")
    print()
    
    if tests_failed == 0:
        print("🎉 ALL TESTS PASSED! API is working correctly.")
    elif tests_passed > tests_failed:
        print("⚠️  Most tests passed, but some issues found.")
    else:
        print("❌ Multiple test failures detected. Review the errors above.")
    
    print("=" * 60)
    
    return tests_passed, tests_failed


if __name__ == "__main__":
    print("\n🚀 Starting Critical Path API Tests...")
    print("   Make sure the API is running: uvicorn src.main_v2:app --reload\n")
    
    try:
        passed, failed = run_critical_path_tests()
        sys.exit(0 if failed == 0 else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        sys.exit(1)
