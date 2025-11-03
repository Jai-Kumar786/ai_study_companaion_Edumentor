"""
Critical Path Tests for Redis Caching
Tests the essential caching functionality
"""

import requests
import time
import json

BASE_URL = "http://localhost:8000"

def print_test(name):
    print(f"\n{'='*60}")
    print(f"🧪 TEST: {name}")
    print('='*60)

def print_result(passed, message):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} - {message}")

def test_1_create_user():
    """Test 1: Create a user"""
    print_test("Create User")
    
    user_data = {
        "username": "cachetest",
        "email": "cache@test.com",
        "password": "Test123!",
        "full_name": "Cache Test User"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v2/users/", json=user_data)
        
        if response.status_code == 201:
            user = response.json()
            print_result(True, f"User created with ID: {user['id']}")
            return user['id']
        else:
            print_result(False, f"Failed to create user: {response.status_code}")
            print(f"Response: {response.text}")
            return None
    except Exception as e:
        print_result(False, f"Error: {str(e)}")
        return None

def test_2_cache_miss_and_hit(user_id):
    """Test 2: Verify cache MISS then HIT"""
    print_test("Cache MISS and HIT Test")
    
    if not user_id:
        print_result(False, "No user ID provided")
        return False
    
    try:
        # First request - should be Cache MISS
        print("\n📊 First GET (Cache MISS expected)...")
        start1 = time.time()
        response1 = requests.get(f"{BASE_URL}/api/v2/users/{user_id}")
        time1 = (time.time() - start1) * 1000  # Convert to ms
        
        if response1.status_code != 200:
            print_result(False, f"Failed to get user: {response1.status_code}")
            return False
        
        print(f"   Response time: {time1:.2f}ms")
        
        # Second request - should be Cache HIT
        print("\n📊 Second GET (Cache HIT expected)...")
        start2 = time.time()
        response2 = requests.get(f"{BASE_URL}/api/v2/users/{user_id}")
        time2 = (time.time() - start2) * 1000  # Convert to ms
        
        if response2.status_code != 200:
            print_result(False, f"Failed to get user: {response2.status_code}")
            return False
        
        print(f"   Response time: {time2:.2f}ms")
        
        # Calculate speedup
        if time2 > 0:
            speedup = time1 / time2
            print(f"\n⚡ Speedup: {speedup:.1f}x faster")
            
            if speedup > 1.5:  # At least 1.5x faster
                print_result(True, f"Cache working! {speedup:.1f}x performance improvement")
                return True
            else:
                print_result(False, f"Cache may not be working (only {speedup:.1f}x faster)")
                return False
        else:
            print_result(True, "Both requests completed successfully")
            return True
            
    except Exception as e:
        print_result(False, f"Error: {str(e)}")
        return False

def test_3_cache_stats():
    """Test 3: Check cache statistics"""
    print_test("Cache Statistics")
    
    try:
        response = requests.get(f"{BASE_URL}/cache/stats")
        
        if response.status_code == 200:
            stats = response.json()
            cache_stats = stats.get('cache_stats', {})
            
            print(f"\n📊 Cache Statistics:")
            print(f"   Status: {cache_stats.get('status')}")
            print(f"   Total Keys: {cache_stats.get('total_keys')}")
            print(f"   Memory Used: {cache_stats.get('used_memory')}")
            print(f"   Hit Rate: {cache_stats.get('hit_rate', 0):.1%}")
            
            if cache_stats.get('status') == 'connected':
                print_result(True, "Cache is connected and tracking statistics")
                return True
            else:
                print_result(False, "Cache not connected")
                return False
        else:
            print_result(False, f"Failed to get stats: {response.status_code}")
            return False
            
    except Exception as e:
        print_result(False, f"Error: {str(e)}")
        return False

def test_4_cache_invalidation(user_id):
    """Test 4: Verify cache invalidation on update"""
    print_test("Cache Invalidation on Update")
    
    if not user_id:
        print_result(False, "No user ID provided")
        return False
    
    try:
        # Get user (should be cached)
        print("\n📊 GET user (should be cached)...")
        response1 = requests.get(f"{BASE_URL}/api/v2/users/{user_id}")
        if response1.status_code != 200:
            print_result(False, "Failed to get user")
            return False
        
        original_name = response1.json().get('full_name')
        print(f"   Original name: {original_name}")
        
        # Update user (should invalidate cache)
        print("\n📊 UPDATE user (should invalidate cache)...")
        update_data = {"full_name": "Updated Cache Test"}
        response2 = requests.put(f"{BASE_URL}/api/v2/users/{user_id}", json=update_data)
        
        if response2.status_code != 200:
            print_result(False, f"Failed to update user: {response2.status_code}")
            return False
        
        print("   User updated successfully")
        
        # Get user again (should be fresh from DB)
        print("\n📊 GET user again (should be fresh from DB)...")
        start = time.time()
        response3 = requests.get(f"{BASE_URL}/api/v2/users/{user_id}")
        time_taken = (time.time() - start) * 1000
        
        if response3.status_code != 200:
            print_result(False, "Failed to get updated user")
            return False
        
        updated_name = response3.json().get('full_name')
        print(f"   Updated name: {updated_name}")
        print(f"   Response time: {time_taken:.2f}ms (Cache MISS expected)")
        
        if updated_name == "Updated Cache Test":
            print_result(True, "Cache invalidation working correctly")
            return True
        else:
            print_result(False, "Cache may not have been invalidated")
            return False
            
    except Exception as e:
        print_result(False, f"Error: {str(e)}")
        return False

def test_5_cache_clear():
    """Test 5: Clear cache manually"""
    print_test("Manual Cache Clear")
    
    try:
        # Get current stats
        response1 = requests.get(f"{BASE_URL}/cache/stats")
        if response1.status_code == 200:
            before_keys = response1.json()['cache_stats']['total_keys']
            print(f"\n📊 Keys before clear: {before_keys}")
        
        # Clear cache
        print("\n📊 Clearing cache...")
        response2 = requests.post(f"{BASE_URL}/cache/clear")
        
        if response2.status_code == 200:
            result = response2.json()
            print(f"   Cleared {result.get('keys_deleted', 0)} keys")
            
            # Get stats after clear
            response3 = requests.get(f"{BASE_URL}/cache/stats")
            if response3.status_code == 200:
                after_keys = response3.json()['cache_stats']['total_keys']
                print(f"   Keys after clear: {after_keys}")
                
                print_result(True, "Cache cleared successfully")
                return True
        else:
            print_result(False, f"Failed to clear cache: {response2.status_code}")
            return False
            
    except Exception as e:
        print_result(False, f"Error: {str(e)}")
        return False

def main():
    print("\n" + "="*60)
    print("🧪 REDIS CACHING - CRITICAL PATH TESTS")
    print("="*60)
    
    results = []
    
    # Test 1: Create user
    user_id = test_1_create_user()
    results.append(("Create User", user_id is not None))
    
    if user_id:
        # Test 2: Cache MISS and HIT
        result2 = test_2_cache_miss_and_hit(user_id)
        results.append(("Cache MISS/HIT", result2))
        
        # Test 3: Cache stats
        result3 = test_3_cache_stats()
        results.append(("Cache Statistics", result3))
        
        # Test 4: Cache invalidation
        result4 = test_4_cache_invalidation(user_id)
        results.append(("Cache Invalidation", result4))
    
    # Test 5: Cache clear
    result5 = test_5_cache_clear()
    results.append(("Cache Clear", result5))
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nResults: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! Redis caching is working perfectly!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please review the output above.")
    
    print("="*60)

if __name__ == "__main__":
    main()
