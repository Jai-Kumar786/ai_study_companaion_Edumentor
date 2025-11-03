"""
Question repository for question management operations
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from datetime import datetime
import logging

from ..models import Question
from .base import BaseRepository

logger = logging.getLogger(__name__)


class QuestionRepository(BaseRepository[Question]):
    """Repository for Question model"""
    
    def __init__(self, db: Session):
        super().__init__(Question, db)
    
    def create_question(self, session_id: int, question_data: dict) -> Question:
        """Create a new question for a session"""
        try:
            question_data['session_id'] = session_id
            question = self.create(question_data)
            logger.info(f"Created question {question.id} for session {session_id}")
            return question
        except Exception as e:
            logger.error(f"Failed to create question: {e}")
            raise
    
    def get_session_questions(self, session_id: int) -> List[Question]:
        """Get all questions for a session"""
        try:
            return self.db.query(Question)\
                .filter(Question.session_id == session_id)\
                .order_by(Question.created_at)\
                .all()
        except Exception as e:
            logger.error(f"Failed to get questions for session {session_id}: {e}")
            raise
    
    def answer_question(
        self,
        question_id: int,
        user_answer: str,
        time_taken: Optional[int] = None
    ) -> Optional[Question]:
        """Record user's answer to a question"""
        try:
            question = self.get(question_id)
            if not question:
                return None
            
            # Check if answer is correct
            is_correct = user_answer.strip().lower() == question.correct_answer.strip().lower()
            
            update_data = {
                'user_answer': user_answer,
                'is_correct': is_correct,
                'answered_at': datetime.now()
            }
            
            if time_taken is not None:
                update_data['time_taken_seconds'] = time_taken
            
            return self.update(question_id, update_data)
            
        except Exception as e:
            logger.error(f"Failed to answer question {question_id}: {e}")
            raise
    
    def get_question_statistics(self, session_id: int) -> Dict[str, Any]:
        """Get statistics for questions in a session"""
        try:
            questions = self.get_session_questions(session_id)
            
            if not questions:
                return {
                    'total_questions': 0,
                    'answered': 0,
                    'correct': 0,
                    'accuracy': 0,
                    'average_time': 0
                }
            
            answered = [q for q in questions if q.user_answer is not None]
            correct = [q for q in answered if q.is_correct]
            
            times = [q.time_taken_seconds for q in answered if q.time_taken_seconds]
            avg_time = sum(times) / len(times) if times else 0
            
            accuracy = (len(correct) / len(answered) * 100) if answered else 0
            
            return {
                'total_questions': len(questions),
                'answered': len(answered),
                'correct': len(correct),
                'accuracy': round(accuracy, 2),
                'average_time': round(avg_time, 2),
                'by_difficulty': self._count_by_difficulty(questions),
                'by_type': self._count_by_type(questions)
            }
        except Exception as e:
            logger.error(f"Failed to get question statistics: {e}")
            raise
    
    def _count_by_difficulty(self, questions: List[Question]) -> Dict[str, int]:
        """Count questions by difficulty level"""
        counts = {}
        for q in questions:
            difficulty = q.difficulty or 'unknown'
            counts[difficulty] = counts.get(difficulty, 0) + 1
        return counts
    
    def _count_by_type(self, questions: List[Question]) -> Dict[str, int]:
        """Count questions by type"""
        counts = {}
        for q in questions:
            q_type = q.question_type or 'unknown'
            counts[q_type] = counts.get(q_type, 0) + 1
        return counts
    
    def get_unanswered_questions(self, session_id: int) -> List[Question]:
        """Get all unanswered questions in a session"""
        try:
            return self.db.query(Question)\
                .filter(
                    Question.session_id == session_id,
                    Question.user_answer.is_(None)
                )\
                .order_by(Question.created_at)\
                .all()
        except Exception as e:
            logger.error(f"Failed to get unanswered questions: {e}")
            raise
