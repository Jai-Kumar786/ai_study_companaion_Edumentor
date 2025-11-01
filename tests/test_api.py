"""
API Endpoint Tests
Tests for all FastAPI endpoints
"""

import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


class TestHealthEndpoint:
    """Test health check endpoint"""
    
    def test_health_check_success(self):
        """Test health endpoint returns 200"""
        response = client.get("/health")
        assert response.status_code == 200
        
    def test_health_check_response_format(self):
        """Test health endpoint response format"""
        response = client.get("/health")
        data = response.json()
        
        assert "status" in data
        assert "version" in data
        assert "features_available" in data
        assert data["status"] == "healthy"
        
    def test_health_check_features(self):
        """Test health endpoint lists all features"""
        response = client.get("/health")
        data = response.json()
        features = data["features_available"]
        
        assert features["summarization"] is True
        assert features["question_generation"] is True
        assert features["conversation"] is True
        assert features["recommendations"] is True
        assert features["analytics"] is True


class TestSummarizationEndpoint:
    """Test text summarization endpoint"""
    
    def test_summarize_success(self):
        """Test successful summarization"""
        response = client.post(
            "/summarize",
            json={
                "text": "Artificial intelligence is transforming education through personalized learning experiences. Machine learning algorithms can adapt to individual student needs.",
                "max_length": 130
            }
        )
        assert response.status_code == 200
        
    def test_summarize_response_format(self):
        """Test summarization response format"""
        response = client.post(
            "/summarize",
            json={
                "text": "This is a test text for summarization. It contains multiple sentences.",
                "max_length": 50
            }
        )
        data = response.json()
        
        assert "summary" in data
        assert "method" in data
        assert "confidence" in data
        assert isinstance(data["summary"], str)
        assert isinstance(data["confidence"], (int, float))
        
    def test_summarize_short_text(self):
        """Test summarization with short text"""
        response = client.post(
            "/summarize",
            json={
                "text": "Short text.",
                "max_length": 130
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["summary"]) > 0
        
    def test_summarize_missing_text(self):
        """Test summarization without text"""
        response = client.post(
            "/summarize",
            json={"max_length": 130}
        )
        assert response.status_code == 422  # Validation error
        
    def test_summarize_empty_text(self):
        """Test summarization with empty text"""
        response = client.post(
            "/summarize",
            json={"text": "", "max_length": 130}
        )
        # Should handle gracefully
        assert response.status_code in [200, 400, 500]
        
    def test_summarize_long_text(self):
        """Test summarization with long text"""
        long_text = " ".join(["This is a test sentence."] * 100)
        response = client.post(
            "/summarize",
            json={"text": long_text, "max_length": 130}
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["summary"]) <= 500  # Reasonable summary length


class TestQuestionGenerationEndpoint:
    """Test question generation endpoint"""
    
    def test_generate_questions_success(self):
        """Test successful question generation"""
        response = client.post(
            "/generate-questions",
            json={
                "text": "Machine learning is a subset of artificial intelligence. It enables systems to learn from data.",
                "num_questions": 5
            }
        )
        assert response.status_code == 200
        
    def test_generate_questions_response_format(self):
        """Test question generation response format"""
        response = client.post(
            "/generate-questions",
            json={
                "text": "Python is a programming language. It is widely used in data science.",
                "num_questions": 3
            }
        )
        data = response.json()
        
        assert "questions" in data
        assert isinstance(data["questions"], list)
        assert len(data["questions"]) > 0
        
    def test_generate_questions_structure(self):
        """Test individual question structure"""
        response = client.post(
            "/generate-questions",
            json={
                "text": "Deep learning uses neural networks. It is used in image recognition.",
                "num_questions": 3
            }
        )
        data = response.json()
        questions = data["questions"]
        
        for question in questions:
            assert "question" in question
            assert "type" in question
            assert "difficulty" in question
            assert isinstance(question["question"], str)
            
    def test_generate_questions_count(self):
        """Test question count parameter"""
        for count in [3, 5, 10]:
            response = client.post(
                "/generate-questions",
                json={
                    "text": "This is test text for question generation. " * 10,
                    "num_questions": count
                }
            )
            data = response.json()
            # Should generate requested number or close to it
            assert len(data["questions"]) >= min(count - 2, 1)
            
    def test_generate_questions_missing_text(self):
        """Test question generation without text"""
        response = client.post(
            "/generate-questions",
            json={"num_questions": 5}
        )
        assert response.status_code == 422  # Validation error


class TestChatEndpoint:
    """Test AI chat endpoint"""
    
    def test_chat_success(self):
        """Test successful chat interaction"""
        response = client.post(
            "/chat",
            json={
                "question": "What is machine learning?",
                "context": "Machine learning is a subset of AI."
            }
        )
        assert response.status_code == 200
        
    def test_chat_response_format(self):
        """Test chat response format"""
        response = client.post(
            "/chat",
            json={
                "question": "Explain neural networks",
                "context": ""
            }
        )
        data = response.json()
        
        assert "answer" in data
        assert "confidence" in data
        assert "sources" in data
        assert isinstance(data["answer"], str)
        assert isinstance(data["confidence"], (int, float))
        assert isinstance(data["sources"], list)
        
    def test_chat_without_context(self):
        """Test chat without context"""
        response = client.post(
            "/chat",
            json={"question": "What is AI?"}
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["answer"]) > 0
        
    def test_chat_with_context(self):
        """Test chat with context"""
        response = client.post(
            "/chat",
            json={
                "question": "What does this mean?",
                "context": "Artificial intelligence enables machines to learn."
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["answer"]) > 0
        
    def test_chat_missing_question(self):
        """Test chat without question"""
        response = client.post(
            "/chat",
            json={"context": "Some context"}
        )
        assert response.status_code == 422  # Validation error


class TestTrackInteractionEndpoint:
    """Test interaction tracking endpoint"""
    
    def test_track_interaction_success(self):
        """Test successful interaction tracking"""
        response = client.post(
            "/track-interaction",
            json={
                "user_id": "test_user",
                "session_data": {
                    "topics_engaged": ["machine_learning"],
                    "accuracy": 0.85,
                    "session_duration": 30
                }
            }
        )
        assert response.status_code == 200
        
    def test_track_interaction_response(self):
        """Test tracking response format"""
        response = client.post(
            "/track-interaction",
            json={
                "user_id": "test_user_2",
                "session_data": {
                    "topics_engaged": ["python"],
                    "accuracy": 0.75
                }
            }
        )
        data = response.json()
        
        assert "status" in data
        assert data["status"] == "success"
        assert "user_profile_updated" in data
        
    def test_track_interaction_with_question_data(self):
        """Test tracking with question data"""
        response = client.post(
            "/track-interaction",
            json={
                "user_id": "test_user_3",
                "session_data": {
                    "topics_engaged": ["statistics"],
                    "accuracy": 0.90
                },
                "question_data": {
                    "question_id": "q123",
                    "correct": True,
                    "time_to_answer": 30
                }
            }
        )
        assert response.status_code == 200


class TestRecommendationsEndpoint:
    """Test recommendations endpoint"""
    
    def test_recommendations_success(self):
        """Test successful recommendation generation"""
        response = client.post(
            "/recommendations",
            json={
                "user_id": "test_user",
                "recommendation_type": "hybrid",
                "n_recommendations": 5
            }
        )
        assert response.status_code == 200
        
    def test_recommendations_response_format(self):
        """Test recommendations response format"""
        response = client.post(
            "/recommendations",
            json={
                "user_id": "test_user",
                "recommendation_type": "hybrid",
                "n_recommendations": 3
            }
        )
        data = response.json()
        
        assert "user_id" in data
        assert "recommendations" in data
        assert isinstance(data["recommendations"], list)
        
    def test_recommendations_types(self):
        """Test different recommendation types"""
        types = ["collaborative", "content_based", "hybrid"]
        
        for rec_type in types:
            response = client.post(
                "/recommendations",
                json={
                    "user_id": "test_user",
                    "recommendation_type": rec_type,
                    "n_recommendations": 5
                }
            )
            assert response.status_code == 200


class TestAnalyticsEndpoint:
    """Test analytics endpoint"""
    
    def test_analytics_success(self):
        """Test successful analytics retrieval"""
        response = client.post(
            "/analytics",
            json="test_user"
        )
        assert response.status_code == 200
        
    def test_analytics_response_format(self):
        """Test analytics response format"""
        response = client.post(
            "/analytics",
            json="test_user"
        )
        data = response.json()
        
        assert "user_id" in data
        assert "analytics" in data
        
    def test_analytics_new_user(self):
        """Test analytics for new user"""
        response = client.post(
            "/analytics",
            json="brand_new_user"
        )
        assert response.status_code == 200
        # Should handle new users gracefully


class TestDemoDataEndpoint:
    """Test demo data generation endpoint"""
    
    def test_demo_data_success(self):
        """Test successful demo data generation"""
        response = client.get("/demo-data")
        assert response.status_code == 200
        
    def test_demo_data_response_format(self):
        """Test demo data response format"""
        response = client.get("/demo-data")
        data = response.json()
        
        assert "status" in data
        assert "demo_users" in data
        assert isinstance(data["demo_users"], list)


class TestRootEndpoint:
    """Test root endpoint"""
    
    def test_root_success(self):
        """Test root endpoint returns 200"""
        response = client.get("/")
        assert response.status_code == 200
        
    def test_root_response_format(self):
        """Test root endpoint response format"""
        response = client.get("/")
        data = response.json()
        
        assert "message" in data
        assert "status" in data
        assert "features" in data


class TestErrorHandling:
    """Test error handling across endpoints"""
    
    def test_invalid_endpoint(self):
        """Test accessing invalid endpoint"""
        response = client.get("/invalid-endpoint")
        assert response.status_code == 404
        
    def test_invalid_method(self):
        """Test using wrong HTTP method"""
        response = client.get("/summarize")  # Should be POST
        assert response.status_code == 405
        
    def test_malformed_json(self):
        """Test sending malformed JSON"""
        response = client.post(
            "/summarize",
            data="not valid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code in [400, 422]


class TestPerformance:
    """Test API performance"""
    
    def test_response_time_health(self):
        """Test health endpoint response time"""
        import time
        start = time.time()
        response = client.get("/health")
        duration = time.time() - start
        
        assert response.status_code == 200
        assert duration < 1.0  # Should respond within 1 second
        
    def test_response_time_summarize(self):
        """Test summarization response time"""
        import time
        start = time.time()
        response = client.post(
            "/summarize",
            json={
                "text": "Test text for performance measurement.",
                "max_length": 50
            }
        )
        duration = time.time() - start
        
        assert response.status_code == 200
        assert duration < 30.0  # Should respond within 30 seconds


# Pytest configuration
@pytest.fixture(scope="module")
def test_client():
    """Create test client"""
    return client


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
