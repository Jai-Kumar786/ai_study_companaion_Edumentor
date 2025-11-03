"""
Comprehensive Authentication System Testing
Tests JWT token creation, user registration, login, and protected endpoints
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import requests
import json
from datetime import datetime

# API Base URL
BASE_URL = "http://localhost:8000"

# Test user credentials
TEST_USER = {
    "username": "auth_test_user",
    "email": "auth_test@example.com",
    "password": "TestPassword123!",
    "full_name": "Auth Test User"
}

# Store tokens
tokens = {
    "access_token": None,
    "refresh_token": None
}

def print_header(title):
    """Print formatted test header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")

def print_test(test_name):
    """Print test name"""
    print(f"[TEST] {test_name}...")

def print_pass(message):
    """Print pass message"""
    print(f"[PASS] {message}")

def print_fail(message):
    """Print fail message"""
    print(f"[FAIL] {message}")

def print_info(message):
    """Print info message"""
    print(f"[INFO] {message}")

def test_health_check():
    """Test API health endpoint"""
    print_test("Health Check")
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        
        if response.status_code == 200:
            print_pass("API is healthy and running")
            return True
        else:
            print_fail(f"Health check failed with status {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Could not connect to API: {e}")
        print_info("Make sure the API is running: uvicorn src.main_v2:app --reload")
        return False

def test_user_registration():
    """Test user registration endpoint"""
    print_test("User Registration")
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json=TEST_USER
        )
        
        if response.status_code == 201:
            data = response.json()
            print_pass(f"User registered successfully: {data['username']}")
            print_info(f"User ID: {data['id']}")
            print_info(f"Email: {data['email']}")
            return True
        elif response.status_code == 400:
            error = response.json()
            if "already registered" in error.get("detail", ""):
                print_info("User already exists (expected if running multiple times)")
                return True
            else:
                print_fail(f"Registration failed: {error.get('detail')}")
                return False
        else:
            print_fail(f"Registration failed with status {response.status_code}")
            print_info(f"Response: {response.text}")
            return False
    except Exception as e:
        print_fail(f"Registration error: {e}")
        return False

def test_login_oauth2():
    """Test login with OAuth2 form (standard)"""
    print_test("Login with OAuth2 Form")
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            data={
                "username": TEST_USER["username"],
                "password": TEST_USER["password"]
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            tokens["access_token"] = data["access_token"]
            tokens["refresh_token"] = data["refresh_token"]
            
            print_pass("Login successful")
            print_info(f"Token type: {data['token_type']}")
            print_info(f"Expires in: {data['expires_in']} seconds")
            print_info(f"Access token (first 50 chars): {data['access_token'][:50]}...")
            return True
        else:
            print_fail(f"Login failed with status {response.status_code}")
            print_info(f"Response: {response.text}")
            return False
    except Exception as e:
        print_fail(f"Login error: {e}")
        return False

def test_login_json():
    """Test login with JSON body (alternative)"""
    print_test("Login with JSON Body")
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login/json",
            json={
                "username": TEST_USER["username"],
                "password": TEST_USER["password"]
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            print_pass("JSON login successful")
            print_info(f"Token type: {data['token_type']}")
            return True
        else:
            print_fail(f"JSON login failed with status {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"JSON login error: {e}")
        return False

def test_get_current_user():
    """Test getting current user info with token"""
    print_test("Get Current User Info")
    
    if not tokens["access_token"]:
        print_fail("No access token available")
        return False
    
    try:
        response = requests.get(
            f"{BASE_URL}/auth/me",
            headers={"Authorization": f"Bearer {tokens['access_token']}"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print_pass("Retrieved current user info")
            print_info(f"Username: {data['username']}")
            print_info(f"Email: {data['email']}")
            print_info(f"Full Name: {data.get('full_name', 'N/A')}")
            print_info(f"Active: {data['is_active']}")
            return True
        else:
            print_fail(f"Failed to get user info: {response.status_code}")
            print_info(f"Response: {response.text}")
            return False
    except Exception as e:
        print_fail(f"Get user info error: {e}")
        return False

def test_protected_endpoint_without_token():
    """Test accessing protected endpoint without token"""
    print_test("Access Protected Endpoint Without Token")
    
    try:
        response = requests.get(f"{BASE_URL}/auth/me")
        
        if response.status_code == 401:
            print_pass("Correctly rejected request without token")
            return True
        else:
            print_fail(f"Unexpected status code: {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Test error: {e}")
        return False

def test_protected_endpoint_with_invalid_token():
    """Test accessing protected endpoint with invalid token"""
    print_test("Access Protected Endpoint With Invalid Token")
    
    try:
        response = requests.get(
            f"{BASE_URL}/auth/me",
            headers={"Authorization": "Bearer invalid_token_here"}
        )
        
        if response.status_code == 401:
            print_pass("Correctly rejected invalid token")
            return True
        else:
            print_fail(f"Unexpected status code: {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Test error: {e}")
        return False

def test_refresh_token():
    """Test refreshing access token"""
    print_test("Refresh Access Token")
    
    if not tokens["refresh_token"]:
        print_fail("No refresh token available")
        return False
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/refresh",
            json={"refresh_token": tokens["refresh_token"]}
        )
        
        if response.status_code == 200:
            data = response.json()
            old_access_token = tokens["access_token"][:30]
            tokens["access_token"] = data["access_token"]
            tokens["refresh_token"] = data["refresh_token"]
            
            print_pass("Token refreshed successfully")
            print_info(f"Old token (first 30): {old_access_token}...")
            print_info(f"New token (first 30): {data['access_token'][:30]}...")
            return True
        else:
            print_fail(f"Token refresh failed: {response.status_code}")
            print_info(f"Response: {response.text}")
            return False
    except Exception as e:
        print_fail(f"Token refresh error: {e}")
        return False

def test_change_password():
    """Test password change"""
    print_test("Change Password")
    
    if not tokens["access_token"]:
        print_fail("No access token available")
        return False
    
    try:
        new_password = "NewTestPassword456!"
        
        # Change password
        response = requests.post(
            f"{BASE_URL}/auth/change-password",
            json={
                "old_password": TEST_USER["password"],
                "new_password": new_password
            },
            headers={"Authorization": f"Bearer {tokens['access_token']}"}
        )
        
        if response.status_code == 200:
            print_pass("Password changed successfully")
            
            # Try logging in with new password
            login_response = requests.post(
                f"{BASE_URL}/auth/login/json",
                json={
                    "username": TEST_USER["username"],
                    "password": new_password
                }
            )
            
            if login_response.status_code == 200:
                print_pass("Login with new password successful")
                
                # Change back to original password
                change_back_response = requests.post(
                    f"{BASE_URL}/auth/change-password",
                    json={
                        "old_password": new_password,
                        "new_password": TEST_USER["password"]
                    },
                    headers={"Authorization": f"Bearer {login_response.json()['access_token']}"}
                )
                
                if change_back_response.status_code == 200:
                    print_info("Password changed back to original")
                
                return True
            else:
                print_fail("Could not login with new password")
                return False
        else:
            print_fail(f"Password change failed: {response.status_code}")
            print_info(f"Response: {response.text}")
            return False
    except Exception as e:
        print_fail(f"Password change error: {e}")
        return False

def test_logout():
    """Test logout endpoint"""
    print_test("Logout")
    
    if not tokens["access_token"]:
        print_fail("No access token available")
        return False
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/logout",
            headers={"Authorization": f"Bearer {tokens['access_token']}"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print_pass("Logout successful")
            print_info(f"Message: {data['message']}")
            return True
        else:
            print_fail(f"Logout failed: {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Logout error: {e}")
        return False

def test_invalid_credentials():
    """Test login with invalid credentials"""
    print_test("Login with Invalid Credentials")
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login/json",
            json={
                "username": TEST_USER["username"],
                "password": "WrongPassword123!"
            }
        )
        
        if response.status_code == 401:
            print_pass("Correctly rejected invalid credentials")
            return True
        else:
            print_fail(f"Unexpected status code: {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Test error: {e}")
        return False

def run_all_tests():
    """Run all authentication tests"""
    print_header("AUTHENTICATION SYSTEM COMPREHENSIVE TESTING")
    
    tests = [
        ("Health Check", test_health_check),
        ("User Registration", test_user_registration),
        ("Login (OAuth2)", test_login_oauth2),
        ("Login (JSON)", test_login_json),
        ("Get Current User", test_get_current_user),
        ("Protected Endpoint Without Token", test_protected_endpoint_without_token),
        ("Protected Endpoint With Invalid Token", test_protected_endpoint_with_invalid_token),
        ("Refresh Token", test_refresh_token),
        ("Change Password", test_change_password),
        ("Invalid Credentials", test_invalid_credentials),
        ("Logout", test_logout),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print_header(f"TEST: {test_name}")
        result = test_func()
        results.append((test_name, result))
        print()
    
    # Print summary
    print_header("TEST SUMMARY")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status} - {test_name}")
    
    print("\n" + "=" * 80)
    print(f"  TOTAL: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    print("=" * 80 + "\n")
    
    if passed == total:
        print("[SUCCESS] All authentication tests passed successfully!")
    else:
        print(f"[WARNING] {total - passed} test(s) failed")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
