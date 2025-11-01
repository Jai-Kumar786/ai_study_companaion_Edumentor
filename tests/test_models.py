"""
AI Model Tests
Tests for AI/ML components
"""

import pytest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.summarization.summarization import TextSummarizer
from src.question_generation.generator import QuestionGenerator


class TestTextSummarizer:
    """Test text summarization functionality"""
    
    @pytest.fixture
    def summarizer(self):
        """Create summarizer instance"""
        return TextSummarizer()
    
    def test_summarizer_initialization(self, summarizer):
        """Test summarizer initializes correctly"""
        assert summarizer is not None
        assert hasattr(summarizer, 'summarizer')
        
    def test_extractive_summary(self, summarizer):
        """Test extractive summarization"""
        text = "This is the first sentence. This is the second sentence. This is the third sentence."
        result = summarizer.extractive_summary(text, max_length=50)
        
        assert "summary" in result
        assert "method" in result
        assert result["method"] == "extractive"
        assert len(result["summary"]) > 0
        
    def test_extractive_summary_short_text(self, summarizer):
        """Test extractive summarization with short text"""
        text = "Short text."
        result = summarizer.extractive_summary(text, max_length=50)
        
        assert result["summary"] == text
        assert result["method"] == "extractive"
        
    def test_abstractive_summary(self, summarizer):
        """Test abstractive summarization"""
        text = "Artificial intelligence is transforming education. Machine learning enables personalized learning experiences."
        result = summarizer.abstractive_summary(text, max_length=50)
        
        assert "summary" in result
        assert "method" in result
        assert len(result["summary"]) > 0
        
    def test_abstractive_summary_fallback(self, summarizer):
        """Test abstractive summarization fallback"""
        # Very short text should trigger fallback
        text = "Hi."
        result = summarizer.abstractive_summary(text, max_length=50)
        
        assert "summary" in result
        assert len(result["summary"]) > 0
        
    def test_summary_length_constraint(self, summarizer):
        """Test summary respects length constraints"""
        long_text = " ".join(["This is a test sentence."] * 50)
        result = summarizer.abstractive_summary(long_text, max_length=100)
        
        # Summary should be shorter than original
        assert len(result["summary"]) < len(long_text)
        
    def test_summary_confidence(self, summarizer):
        """Test summary includes confidence score"""
        text = "Machine learning is a subset of AI. It enables systems to learn from data."
        result = summarizer.abstractive_summary(text, max_length=50)
        
        if "confidence" in result:
            assert 0 <= result["confidence"] <= 1


class TestQuestionGenerator:
    """Test question generation functionality"""
    
    @pytest.fixture
    def generator(self):
        """Create generator instance"""
        return QuestionGenerator()
    
    def test_generator_initialization(self, generator):
        """Test generator initializes correctly"""
        assert generator is not None
        assert hasattr(generator, 'tokenizer')
        assert hasattr(generator, 'model')
        
    def test_generate_questions(self, generator):
        """Test question generation"""
        text = "Python is a programming language. It is used for data science and web development."
        questions = generator.generate_questions(text, num_questions=3)
        
        assert isinstance(questions, list)
        assert len(questions) > 0
        assert len(questions) <= 3
        
    def test_question_structure(self, generator):
        """Test generated question structure"""
        text = "Machine learning uses algorithms to learn from data."
        questions = generator.generate_questions(text, num_questions=2)
        
        for question in questions:
            assert "question" in question
            assert "type" in question
            assert "difficulty" in question
            assert isinstance(question["question"], str)
            assert len(question["question"]) > 0
            
    def test_question_types(self, generator):
        """Test question type classification"""
        text = "Artificial intelligence is transforming industries."
        questions = generator.generate_questions(text, num_questions=5)
        
        valid_types = ["factual", "analytical", "yes_no", "open_ended"]
        for question in questions:
            assert question["type"] in valid_types
            
    def test_question_count(self, generator):
        """Test question count parameter"""
        text = "Deep learning is a subset of machine learning. It uses neural networks."
        
        for count in [3, 5, 10]:
            questions = generator.generate_questions(text, num_questions=count)
            # Should generate requested number or close to it
            assert len(questions) >= min(count - 2, 1)
            assert len(questions) <= count
            
    def test_classify_question_type(self, generator):
        """Test question type classification"""
        test_cases = [
            ("What is machine learning?", "factual"),
            ("How does AI work?", "analytical"),
            ("Is Python easy to learn?", "yes_no"),
        ]
        
        for question, expected_type in test_cases:
            result = generator._classify_question_type(question)
            assert result == expected_type
            
    def test_empty_text(self, generator):
        """Test question generation with empty text"""
        questions = generator.generate_questions("", num_questions=3)
        # Should handle gracefully
        assert isinstance(questions, list)


class TestModelIntegration:
    """Test integration between models"""
    
    def test_summarize_then_generate_questions(self):
        """Test workflow: summarize then generate questions"""
        summarizer = TextSummarizer()
        generator = QuestionGenerator()
        
        text = "Machine learning is a method of data analysis. It automates analytical model building."
        
        # Summarize
        summary_result = summarizer.abstractive_summary(text, max_length=50)
        summary = summary_result["summary"]
        
        # Generate questions from summary
        questions = generator.generate_questions(summary, num_questions=3)
        
        assert len(summary) > 0
        assert len(questions) > 0
        
    def test_model_error_handling(self):
        """Test models handle errors gracefully"""
        summarizer = TextSummarizer()
        generator = QuestionGenerator()
        
        # Test with problematic input
        try:
            summarizer.abstractive_summary("", max_length=50)
            generator.generate_questions("", num_questions=3)
            # Should not raise exceptions
            assert True
        except Exception as e:
            pytest.fail(f"Models should handle errors gracefully: {e}")


class TestModelPerformance:
    """Test model performance"""
    
    def test_summarization_speed(self):
        """Test summarization completes in reasonable time"""
        import time
        summarizer = TextSummarizer()
        
        text = "This is a test text. " * 50
        start = time.time()
        result = summarizer.extractive_summary(text, max_length=100)
        duration = time.time() - start
        
        assert duration < 5.0  # Should complete within 5 seconds
        assert len(result["summary"]) > 0
        
    def test_question_generation_speed(self):
        """Test question generation completes in reasonable time"""
        import time
        generator = QuestionGenerator()
        
        text = "Machine learning is a subset of AI. " * 10
        start = time.time()
        questions = generator.generate_questions(text, num_questions=3)
        duration = time.time() - start
        
        assert duration < 30.0  # Should complete within 30 seconds
        assert len(questions) > 0


# Pytest configuration
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
