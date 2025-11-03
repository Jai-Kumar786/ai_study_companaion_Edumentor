"""
Critical Path Testing for Redis Caching Implementation
Tests essential caching functionality
"""

import requests
import time
import json

BASE_URL = "http://localhost:8000"

def print_test(test_name):
    """Print test header"""
    print("\n" + "="*60)
    print(f"TEST: {test_name}")
    print("="*60)

def print_result(success, message):
    """Print test result"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status}: {message}")

def test_health_check():
    """Test 1: Health check shows cache status"""
    print_test("Health Check with Cache Status")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        data = response.json()
        
        print(f"Status Code: {response.status_code}")
        print(f"Overall Status: {data.get('status')}")
        print(f"Cache Status: {data.get('components', {}).get('cache')}")
        print(f"Caching Available: {data.get('features_available', {}).get('caching')}")
        
        cache_healthy = data.get('components', {}).get('cache') == 'healthy'
        caching_available = data.get('features_available', {}).get('caching') == True
        
        success = cache_healthy and caching_available
        print_result(success, "Cache is healthy and available" if success else "Cache not properly configured")
        return success
        
    except Exception as e:
        print_result(False, f"Health check failed: {e}")
        return False

def test_cache_stats():
    """Test 2: Cache statistics endpoint"""
    print_test("Cache Statistics Endpoint")
    
    try:
        response = requests.get(f"{BASE_URL}/cache/stats", timeout=5)
        data = response.json()
        
        print(f"Status Code: {response.status_code}")
        print(f"Cache Stats: {json.dumps(data.get('cache_stats'), indent=2)}")
        
        stats = data.get('cache_stats', {})
        success = stats.get('status') == 'connected'
        
        print_result(success, f"Cache connected with {stats.get('total_keys', 0)} keys")
        return success
        
    except Exception as e:
        print_result(False, f"Cache stats failed: {e}")
        return False

def test_user_caching():
    """Test 3: User caching (MISS then HIT)"""
    print_test("User Caching - Cache MISS then HIT")
    
    try:
        # First, create a user
        print("\n1. Creating test user...")
        user_data = {
            "username": f"cachetest_{int(time.time())}",
            "email": f"cache{int(time.time())}@test.com",
            "password": "Test123!",
            "full_name": "Cache Test User"
        }
        
        create_response = requests.post(
            f"{BASE_URL}/api/v2/users/",
            json=user_data,
            timeout=5
        )
        
        if create_response.status_code != 200:
            print_result(False, f"Failed to create user: {create_response.status_code}")
            return False
        
        user = create_response.json()
        user_id = user.get('id')
        print(f"   Created user ID: {user_id}")
        
        # Clear cache to ensure clean test
        print("\n2. Clearing cache...")
        requests.post(f"{BASE_URL}/cache/clear?pattern=user:*", timeout=5)
        
        # First GET - should be Cache MISS
        print("\n3. First GET (Cache MISS expected)...")
        start_time = time.time()
        response1 = requests.get(f"{BASE_URL}/api/v2/users/{user_id}", timeout=5)
        time1 = (time.time() - start_time) * 1000
        
        print(f"   Response time: {time1:.2f}ms")
        print(f"   Status: {response1.status_code}")
        
        # Second GET - should be Cache HIT
        print("\n4. Second GET (Cache HIT expected)...")
        start_time = time.time()
        response2 = requests.get(f"{BASE_URL}/api/v2/users/{user_id}", timeout=5)
        time2 = (time.time() - start_time) * 1000
        
        print(f"   Response time: {time2:.2f}ms")
        print(f"   Status: {response2.status_code}")
        
        # Check if second request was faster (cache hit)
        speedup = time1 / time2 if time2 > 0 else 1
        print(f"\n5. Performance:")
        print(f"   First request: {time1:.2f}ms")
        print(f"   Second request: {time2:.2f}ms")
        print(f"   Speedup: {speedup:.2f}x")
        
        # Verify data is same
        data1 = response1.json()
        data2 = response2.json()
        data_matches = data1.get('id') == data2.get('id')
        
        success = (response1.status_code == 200 and 
                  response2.status_code == 200 and 
                  data_matches and
                  speedup > 1.0)  # Second should be faster
        
        print_result(success, 
                    f"Caching works! Second request {speedup:.2f}x faster" if success 
                    else "Caching may not be working properly")
        return success
        
    except Exception as e:
        print_result(False, f"User caching test failed: {e}")
        return False

def test_cache_invalidation():
    """Test 4: Cache invalidation on update"""
    print_test("Cache Invalidation on Update")
    
    try:
        # Create a user
        print("\n1. Creating test user...")
        user_data = {
            "username": f"invalidtest_{int(time.time())}",
            "email": f"invalid{int(time.time())}@test.com",
            "password": "Test123!",
            "full_name": "Invalidation Test"
        }
        
        create_response = requests.post(
            f"{BASE_URL}/api/v2/users/",
            json=user_data,
            timeout=5
        )
        user = create_response.json()
        user_id = user.get('id')
        print(f"   Created user ID: {user_id}")
        
        # Get user to cache it
        print("\n2. Getting user (to cache)...")
        requests.get(f"{BASE_URL}/api/v2/users/{user_id}", timeout=5)
        
        # Update user (should invalidate cache)
        print("\n3. Updating user (should invalidate cache)...")
        update_data = {"full_name": "Updated Name"}
        update_response = requests.put(
            f"{BASE_URL}/api/v2/users/{user_id}",
            json=update_data,
            timeout=5
        )
        
        print(f"   Update status: {update_response.status_code}")
        
        # Get user again (should fetch fresh data)
        print("\n4. Getting user again (should have updated data)...")
        get_response = requests.get(f"{BASE_URL}/api/v2/users/{user_id}", timeout=5)
        updated_user = get_response.json()
        
        print(f"   New full_name: {updated_user.get('full_name')}")
        
        success = updated_user.get('full_name') == "Updated Name"
        print_result(success, "Cache invalidation works!" if success else "Cache not invalidated properly")
        return success
        
    except Exception as e:
        print_result(False, f"Cache invalidation test failed: {e}")
        return False

def test_cache_clear():
    """Test 5: Manual cache clearing"""
    print_test("Manual Cache Clearing")
    
    try:
        # Get initial cache stats
        print("\n1. Getting initial cache stats...")
        stats1 = requests.get(f"{BASE_URL}/cache/stats", timeout=5).json()
        initial_keys = stats1.get('cache_stats', {}).get('total_keys', 0)
        print(f"   Initial keys: {initial_keys}")
        
        # Clear cache
        print("\n2. Clearing all caches...")
        clear_response = requests.post(f"{BASE_URL}/cache/clear", timeout=5)
        clear_data = clear_response.json()
        
        print(f"   Status: {clear_response.status_code}")
        print(f"   Message: {clear_data.get('message')}")
        
        # Get cache stats after clearing
        print("\n3. Getting cache stats after clearing...")
        stats2 = requests.get(f"{BASE_URL}/cache/stats", timeout=5).json()
        final_keys = stats2.get('cache_stats', {}).get('total_keys', 0)
        print(f"   Final keys: {final_keys}")
        
        success = final_keys < initial_keys or initial_keys == 0
        print_result(success, f"Cache cleared successfully (from {initial_keys} to {final_keys} keys)")
        return success
        
    except Exception as e:
        print_result(False, f"Cache clear test failed: {e}")
        return False

def run_all_tests():
    """Run all critical path tests"""
    print("\n" + "🧪 REDIS CACHING - CRITICAL PATH TESTS".center(60, "="))
    print("Testing essential caching functionality\n")
    
    results = []
    
    # Run tests
    results.append(("Health Check", test_health_check()))
    time.sleep(1)
    
    results.append(("Cache Stats", test_cache_stats()))
    time.sleep(1)
    
    results.append(("User Caching", test_user_caching()))
    time.sleep(1)
    
    results.append(("Cache Invalidation", test_cache_invalidation()))
    time.sleep(1)
    
    results.append(("Cache Clear", test_cache_clear()))
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY".center(60))
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("\n" + "-"*60)
    print(f"Results: {passed}/{total} tests passed ({(passed/total*100):.1f}%)")
    print("="*60)
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! Redis caching is working perfectly!")
    elif passed >= total * 0.8:
        print("\n✅ Most tests passed. Minor issues may need attention.")
    else:
        print("\n⚠️  Some tests failed. Please review the implementation.")
    
    return passed == total

if __name__ == "__main__":
    try:
        print("\n⏳ Waiting for API server to be ready...")
        time.sleep(2)
        
        # Check if API is running
        try:
            requests.get(f"{BASE_URL}/health", timeout=5)
            print("✅ API server is ready!\n")
        except:
            print("❌ API server is not running!")
            print("Please start the server with: uvicorn src.main_v2:app --reload")
            exit(1)
        
        # Run tests
        success = run_all_tests()
        exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n\n❌ Test suite failed: {e}")
        exit(1)
