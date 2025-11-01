"""Quick API Test Script"""
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

print("=" * 80)
print("Quick API Test Results")
print("=" * 80)

# Test 1: Health Check
print("\n1. Testing Health Endpoint...")
response = client.get("/health")
print(f"   Status: {response.status_code}")
print(f"   Result: {'✅ PASS' if response.status_code == 200 else '❌ FAIL'}")

# Test 2: Summarization
print("\n2. Testing Summarization Endpoint...")
response = client.post("/summarize", json={
    "text": "Machine learning is a subset of artificial intelligence.",
    "max_length": 50
})
print(f"   Status: {response.status_code}")
print(f"   Result: {'✅ PASS' if response.status_code == 200 else '❌ FAIL'}")
if response.status_code == 200:
    data = response.json()
    print(f"   Has summary: {('summary' in data)}")

# Test 3: Question Generation
print("\n3. Testing Question Generation Endpoint...")
response = client.post("/generate-questions", json={
    "text": "Python is a programming language.",
    "num_questions": 3
})
print(f"   Status: {response.status_code}")
print(f"   Result: {'✅ PASS' if response.status_code == 200 else '❌ FAIL'}")
if response.status_code == 200:
    data = response.json()
    print(f"   Questions generated: {len(data.get('questions', []))}")

# Test 4: Chat
print("\n4. Testing Chat Endpoint...")
response = client.post("/chat", json={
    "question": "What is AI?",
    "context": ""
})
print(f"   Status: {response.status_code}")
print(f"   Result: {'✅ PASS' if response.status_code == 200 else '❌ FAIL'}")

# Test 5: Track Interaction
print("\n5. Testing Track Interaction Endpoint...")
response = client.post("/track-interaction", json={
    "user_id": "test_user",
    "session_data": {
        "topics_engaged": ["python"],
        "accuracy": 0.85
    }
})
print(f"   Status: {response.status_code}")
print(f"   Result: {'✅ PASS' if response.status_code == 200 else '❌ FAIL'}")

# Test 6: Recommendations
print("\n6. Testing Recommendations Endpoint...")
response = client.post("/recommendations", json={
    "user_id": "test_user",
    "recommendation_type": "hybrid",
    "n_recommendations": 3
})
print(f"   Status: {response.status_code}")
print(f"   Result: {'✅ PASS' if response.status_code == 200 else '❌ FAIL'}")

# Test 7: Analytics
print("\n7. Testing Analytics Endpoint...")
response = client.post("/analytics", json="test_user")
print(f"   Status: {response.status_code}")
print(f"   Result: {'✅ PASS' if response.status_code == 200 else '❌ FAIL'}")

print("\n" + "=" * 80)
print("Quick Test Complete!")
print("=" * 80)
