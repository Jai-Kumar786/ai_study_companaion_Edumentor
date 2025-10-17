from transformers import T5ForConditionalGeneration, T5Tokenizer
from typing import List, Dict
import torch


class QuestionGenerator:
    def __init__(self):
        # Use T5-small for fast MVP implementation
        model_name = "t5-small"
        self.tokenizer = T5Tokenizer.from_pretrained(model_name)
        self.model = T5ForConditionalGeneration.from_pretrained(model_name)

    def generate_questions(self, text: str, num_questions: int = 5) -> List[Dict[str, str]]:
        """Generate questions from text using T5 model"""
        # Preprocessing for T5
        input_text = f"generate questions: {text}"

        # Tokenize
        inputs = self.tokenizer(
            input_text,
            max_length=512,
            truncation=True,
            return_tensors="pt"
        )

        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                inputs.input_ids,
                max_length=100,
                num_return_sequences=num_questions,
                temperature=0.7,
                do_sample=True
            )

        questions = []
        for output in outputs:
            question = self.tokenizer.decode(output, skip_special_tokens=True)
            questions.append({
                "question": question,
                "type": self._classify_question_type(question),
                "difficulty": "medium"  # Placeholder for Day 1
            })

        return questions[:num_questions]

    def _classify_question_type(self, question: str) -> str:
        """Simple question type classification"""
        question_lower = question.lower()
        if question_lower.startswith(('what', 'who', 'where')):
            return "factual"
        elif question_lower.startswith(('how', 'why')):
            return "analytical"
        elif question_lower.startswith(('do', 'is', 'are', 'can')):
            return "yes_no"
        else:
            return "open_ended"
