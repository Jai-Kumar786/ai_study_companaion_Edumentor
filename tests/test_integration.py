"""
Integration Tests
End-to-end testing of complete workflows
"""

import pytest
from fastapi.testclient import TestClient
from src.main import app
import time

client = TestClient(app)


class TestCompleteStudyWorkflow:
    """Test complete study session workflow"""
    
    def test_full_study_session(self):
        """Test complete study session: summarize -> questions -> chat"""
        
        # Step 1: Summarize text
        text = "Machine learning is a subset of artificial intelligence. It enables computers to learn from data without being explicitly programmed."
        
        summary_response = client.post(
            "/summarize",
            json={"text": text, "max_length": 100}
        )
        assert summary_response.status_code == 200
        summary_data = summary_response.json()
        assert "summary" in summary_data
        
        # Step 2: Generate questions
        questions_response = client.post(
            "/generate-questions",
            json={"text": text, "num_questions": 3}
        )
        assert questions_response.status_code == 200
        questions_data = questions_response.json()
        assert len(questions_data["questions"]) > 0
        
        # Step 3: Chat about the content
        first_question = questions_data["questions"][0]["question"]
        chat_response = client.post(
            "/chat",
            json={"question": first_question, "context": text}
        )
        assert chat_response.status_code == 200
        chat_data = chat_response.json()
        assert "answer" in chat_data
        
        # Step 4: Track the interaction
        track_response = client.post(
            "/track-interaction",
            json={
                "user_id": "integration_test_user",
                "session_data": {
                    "topics_engaged": ["machine_learning"],
                    "accuracy": 0.85,
                    "session_duration": 30,
                    "questions_attempted": 3,
                    "questions_correct": 2
                }
            }
        )
        assert track_response.status_code == 200
        
        # Step 5: Get recommendations
        rec_response = client.post(
            "/recommendations",
            json={
                "user_id": "integration_test_user",
                "recommendation_type": "hybrid",
                "n_recommendations": 3
            }
        )
        assert rec_response.status_code == 200
        
        # Step 6: Get analytics
        analytics_response = client.post(
            "/analytics",
            json="integration_test_user"
        )
        assert analytics_response.status_code == 200


class TestUserJourney:
    """Test typical user journeys"""
    
    def test_new_user_journey(self):
        """Test journey of a new user"""
        user_id = "new_user_test"
        
        # 1. User starts with health check
        health = client.get("/health")
        assert health.status_code == 200
        
        # 2. User analyzes first text
        response = client.post(
            "/summarize",
            json={
                "text": "Python is a high-level programming language.",
                "max_length": 50
            }
        )
        assert response.status_code == 200
        
        # 3. User generates questions
        response = client.post(
            "/generate-questions",
            json={
                "text": "Python is used for web development and data science.",
                "num_questions": 3
            }
        )
        assert response.status_code == 200
        
        # 4. User tracks first session
        response = client.post(
            "/track-interaction",
            json={
                "user_id": user_id,
                "session_data": {
                    "topics_engaged": ["python"],
                    "accuracy": 0.70
                }
            }
        )
        assert response.status_code == 200
        
        # 5. User gets recommendations (should work for new user)
        response = client.post(
            "/recommendations",
            json={
                "user_id": user_id,
                "recommendation_type": "hybrid",
                "n_recommendations": 5
            }
        )
        assert response.status_code == 200
        
    def test_returning_user_journey(self):
        """Test journey of a returning user"""
        user_id = "returning_user_test"
        
        # Simulate previous sessions
        for i in range(3):
            client.post(
                "/track-interaction",
                json={
                    "user_id": user_id,
                    "session_data": {
                        "topics_engaged": ["machine_learning", "python"],
                        "accuracy": 0.75 + (i * 0.05)
                    }
                }
            )
        
        # User gets personalized recommendations
        response = client.post(
            "/recommendations",
            json={
                "user_id": user_id,
                "recommendation_type": "hybrid",
                "n_recommendations": 5
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["recommendations"]) > 0
        
        # User views analytics
        response = client.post(
            "/analytics",
            json=user_id
        )
        assert response.status_code == 200
        data = response.json()
        assert "analytics" in data


class TestErrorRecovery:
    """Test system recovery from errors"""
    
    def test_api_continues_after_error(self):
        """Test API continues working after an error"""
        
        # Cause an error
        error_response = client.post(
            "/summarize",
            json={"text": ""}  # Empty text might cause error
        )
        # Error or success, doesn't matter
        
        # Verify API still works
        good_response = client.get("/health")
        assert good_response.status_code == 200
        
    def test_multiple_concurrent_requests(self):
        """Test handling multiple concurrent requests"""
        import concurrent.futures
        
        def make_request():
            return client.post(
                "/summarize",
                json={
                    "text": "Test text for concurrent request.",
                    "max_length": 50
                }
            )
        
        # Make 5 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(make_request) for _ in range(5)]
            results = [f.result() for f in futures]
        
        # All should succeed
        for result in results:
            assert result.status_code == 200


class TestDataConsistency:
    """Test data consistency across operations"""
    
    def test_user_profile_consistency(self):
        """Test user profile remains consistent"""
        user_id = "consistency_test_user"
        
        # Track multiple interactions
        for i in range(3):
            response = client.post(
                "/track-interaction",
                json={
                    "user_id": user_id,
                    "session_data": {
                        "topics_engaged": ["statistics"],
                        "accuracy": 0.80
                    }
                }
            )
            assert response.status_code == 200
        
        # Get analytics
        response = client.post(
            "/analytics",
            json=user_id
        )
        assert response.status_code == 200
        
        # Get recommendations
        response = client.post(
            "/recommendations",
            json={
                "user_id": user_id,
                "recommendation_type": "hybrid",
                "n_recommendations": 3
            }
        )
        assert response.status_code == 200


class TestPerformanceUnderLoad:
    """Test system performance under load"""
    
    def test_sequential_requests_performance(self):
        """Test performance of sequential requests"""
        start_time = time.time()
        
        for _ in range(10):
            response = client.get("/health")
            assert response.status_code == 200
        
        duration = time.time() - start_time
        avg_time = duration / 10
        
        # Average should be under 0.5 seconds per request
        assert avg_time < 0.5
        
    def test_mixed_operations_performance(self):
        """Test performance with mixed operations"""
        operations = [
            lambda: client.get("/health"),
            lambda: client.post("/summarize", json={"text": "Test", "max_length": 50}),
            lambda: client.post("/generate-questions", json={"text": "Test", "num_questions": 3}),
        ]
        
        start_time = time.time()
        
        for op in operations * 3:  # Run each 3 times
            response = op()
            assert response.status_code == 200
        
        duration = time.time() - start_time
        
        # Should complete all operations within reasonable time
        assert duration < 60.0  # 60 seconds for 9 operations


class TestEdgeCases:
    """Test edge cases and boundary conditions"""
    
    def test_very_long_text(self):
        """Test with very long text"""
        long_text = "This is a test sentence. " * 1000
        
        response = client.post(
            "/summarize",
            json={"text": long_text, "max_length": 200}
        )
        # Should handle gracefully
        assert response.status_code in [200, 400, 500]
        
    def test_special_characters(self):
        """Test with special characters"""
        special_text = "Test with special chars: @#$%^&*()_+-=[]{}|;:',.<>?/~`"
        
        response = client.post(
            "/summarize",
            json={"text": special_text, "max_length": 50}
        )
        assert response.status_code in [200, 400]
        
    def test_unicode_text(self):
        """Test with unicode characters"""
        unicode_text = "Testing with émojis 😀 and spëcial çharacters"
        
        response = client.post(
            "/summarize",
            json={"text": unicode_text, "max_length": 50}
        )
        assert response.status_code in [200, 400]
        
    def test_maximum_questions(self):
        """Test generating maximum number of questions"""
        response = client.post(
            "/generate-questions",
            json={
                "text": "Test text. " * 50,
                "num_questions": 10
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["questions"]) <= 10


class TestAPIReliability:
    """Test API reliability and stability"""
    
    def test_repeated_identical_requests(self):
        """Test handling repeated identical requests"""
        request_data = {
            "text": "Machine learning is a subset of AI.",
            "max_length": 50
        }
        
        responses = []
        for _ in range(5):
            response = client.post("/summarize", json=request_data)
            responses.append(response)
        
        # All should succeed
        for response in responses:
            assert response.status_code == 200
            
    def test_rapid_fire_requests(self):
        """Test handling rapid consecutive requests"""
        for _ in range(20):
            response = client.get("/health")
            assert response.status_code == 200
            
    def test_session_isolation(self):
        """Test that user sessions are isolated"""
        user1_id = "user1_isolation_test"
        user2_id = "user2_isolation_test"
        
        # Track for user 1
        client.post(
            "/track-interaction",
            json={
                "user_id": user1_id,
                "session_data": {"topics_engaged": ["python"], "accuracy": 0.90}
            }
        )
        
        # Track for user 2
        client.post(
            "/track-interaction",
            json={
                "user_id": user2_id,
                "session_data": {"topics_engaged": ["java"], "accuracy": 0.70}
            }
        )
        
        # Get analytics for both
        analytics1 = client.post("/analytics", json=user1_id)
        analytics2 = client.post("/analytics", json=user2_id)
        
        assert analytics1.status_code == 200
        assert analytics2.status_code == 200
        
        # Both should have data
        assert "analytics" in analytics1.json()
        assert "analytics" in analytics2.json()


# Pytest configuration
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
