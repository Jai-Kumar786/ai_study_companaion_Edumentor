from transformers import pipeline
from typing import Dict, Any


class TextSummarizer:
    def __init__(self):
        # Use DistilBART for speed in MVP
        self.summarizer = pipeline(
            "summarization",
            model="sshleifer/distilbart-cnn-12-6",
            return_all_scores=True
        )

    def extractive_summary(self, text: str, max_length: int = 130) -> Dict[str, Any]:
        """Create extractive summary using sentence ranking"""
        sentences = text.split('. ')
        if len(sentences) <= 2:
            return {"summary": text, "method": "extractive"}

        # Simple implementation for Day 1
        summary = '. '.join(sentences[:2]) + '.'
        return {
            "summary": summary,
            "method": "extractive",
            "original_length": len(text),
            "summary_length": len(summary)
        }

    def abstractive_summary(self, text: str, max_length: int = 130) -> Dict[str, Any]:
        """Create abstractive summary using transformer model"""
        try:
            result = self.summarizer(text, max_length=max_length, min_length=30)
            return {
                "summary": result[0]['summary_text'],
                "method": "abstractive",
                "confidence": result[0].get('score', 0.0)
            }
        except Exception as e:
            # Fallback to extractive
            return self.extractive_summary(text, max_length)
