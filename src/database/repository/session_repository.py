"""
Study session repository for session-specific database operations
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc
from datetime import datetime, timedelta
import logging

from ..models import StudySession, Question
from ..schemas import StudySessionCreate, StudySessionUpdate
from .base import BaseRepository

logger = logging.getLogger(__name__)


class SessionRepository(BaseRepository[StudySession]):
    """Repository for StudySession model with specific operations"""
    
    def __init__(self, db: Session):
        super().__init__(StudySession, db)
    
    def create_session(self, session_data: StudySessionCreate, user_id: int) -> StudySession:
        """
        Create a new study session
        
        Args:
            session_data: Session creation data
            user_id: User ID
            
        Returns:
            Created session instance
        """
        try:
            session_dict = session_data.model_dump()
            session_dict['user_id'] = user_id
            
            # Generate unique session ID if not provided
            if 'session_id' not in session_dict or not session_dict['session_id']:
                session_dict['session_id'] = f"session_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            session = self.create(session_dict)
            logger.info(f"Created session: {session.session_id} for user {user_id}")
            return session
            
        except Exception as e:
            logger.error(f"Failed to create session: {e}")
            raise
    
    def get_by_session_id(self, session_id: str) -> Optional[StudySession]:
        """
        Get session by session ID
        
        Args:
            session_id: Session ID string
            
        Returns:
            Session instance or None
        """
        try:
            return self.db.query(StudySession)\
                .filter(StudySession.session_id == session_id)\
                .first()
        except Exception as e:
            logger.error(f"Failed to get session by ID {session_id}: {e}")
            raise
    
    def get_with_questions(self, session_id: int) -> Optional[StudySession]:
        """
        Get session with all questions eagerly loaded
        
        Args:
            session_id: Session database ID
            
        Returns:
            Session instance with questions or None
        """
        try:
            return self.db.query(StudySession)\
                .options(joinedload(StudySession.questions_detail))\
                .filter(StudySession.id == session_id)\
                .first()
        except Exception as e:
            logger.error(f"Failed to get session with questions for ID {session_id}: {e}")
            raise
    
    def get_user_sessions(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 20,
        include_completed: bool = True
    ) -> List[StudySession]:
        """
        Get all sessions for a user
        
        Args:
            user_id: User ID
            skip: Number of records to skip
            limit: Maximum number of records
            include_completed: Include completed sessions
            
        Returns:
            List of sessions
        """
        try:
            query = self.db.query(StudySession)\
                .filter(StudySession.user_id == user_id)
            
            if not include_completed:
                query = query.filter(StudySession.completed_at.is_(None))
            
            return query.order_by(desc(StudySession.created_at))\
                .offset(skip)\
                .limit(limit)\
                .all()
        except Exception as e:
            logger.error(f"Failed to get sessions for user {user_id}: {e}")
            raise
    
    def get_active_sessions(self, user_id: int) -> List[StudySession]:
        """
        Get active (not completed) sessions for a user
        
        Args:
            user_id: User ID
            
        Returns:
            List of active sessions
        """
        return self.get_user_sessions(user_id, include_completed=False)
    
    def complete_session(
        self,
        session_id: int,
        performance_score: Optional[float] = None
    ) -> Optional[StudySession]:
        """
        Mark a session as completed
        
        Args:
            session_id: Session database ID
            performance_score: Optional performance score
            
        Returns:
            Updated session instance or None
        """
        try:
            update_data = {'completed_at': datetime.now()}
            
            if performance_score is not None:
                update_data['performance_score'] = performance_score
            
            session = self.update(session_id, update_data)
            
            if session:
                logger.info(f"Completed session {session.session_id}")
            
            return session
        except Exception as e:
            logger.error(f"Failed to complete session {session_id}: {e}")
            raise
    
    def update_session_metrics(
        self,
        session_id: int,
        duration_minutes: Optional[int] = None,
        performance_score: Optional[float] = None,
        topics_covered: Optional[List[str]] = None
    ) -> Optional[StudySession]:
        """
        Update session metrics
        
        Args:
            session_id: Session database ID
            duration_minutes: Session duration
            performance_score: Performance score
            topics_covered: List of topics
            
        Returns:
            Updated session instance or None
        """
        try:
            update_data = {}
            
            if duration_minutes is not None:
                update_data['duration_minutes'] = duration_minutes
            
            if performance_score is not None:
                update_data['performance_score'] = performance_score
            
            if topics_covered is not None:
                update_data['topics_covered'] = topics_covered
            
            return self.update(session_id, update_data)
        except Exception as e:
            logger.error(f"Failed to update metrics for session {session_id}: {e}")
            raise
    
    def add_question_to_session(
        self,
        session_id: int,
        question_data: Dict[str, Any]
    ) -> Optional[StudySession]:
        """
        Add a question to session's questions JSON field
        
        Args:
            session_id: Session database ID
            question_data: Question data dictionary
            
        Returns:
            Updated session instance or None
        """
        try:
            session = self.get(session_id)
            if not session:
                return None
            
            questions = session.questions or []
            questions.append(question_data)
            
            return self.update(session_id, {'questions': questions})
        except Exception as e:
            logger.error(f"Failed to add question to session {session_id}: {e}")
            raise
    
    def get_session_statistics(self, session_id: int) -> Dict[str, Any]:
        """
        Get statistics for a session
        
        Args:
            session_id: Session database ID
            
        Returns:
            Dictionary with session statistics
        """
        try:
            session = self.get_with_questions(session_id)
            if not session:
                return {}
            
            # Calculate statistics from questions
            total_questions = len(session.questions_detail) if session.questions_detail else 0
            correct_answers = sum(
                1 for q in (session.questions_detail or [])
                if q.is_correct
            )
            
            accuracy = (correct_answers / total_questions * 100) if total_questions > 0 else 0
            
            # Calculate average time per question
            total_time = sum(
                q.time_taken_seconds or 0
                for q in (session.questions_detail or [])
            )
            avg_time = (total_time / total_questions) if total_questions > 0 else 0
            
            return {
                'session_id': session.session_id,
                'user_id': session.user_id,
                'created_at': session.created_at,
                'completed_at': session.completed_at,
                'duration_minutes': session.duration_minutes,
                'total_questions': total_questions,
                'correct_answers': correct_answers,
                'accuracy_percentage': round(accuracy, 2),
                'average_time_per_question': round(avg_time, 2),
                'performance_score': session.performance_score,
                'topics_covered': session.topics_covered,
                'difficulty_level': session.difficulty_level,
            }
        except Exception as e:
            logger.error(f"Failed to get statistics for session {session_id}: {e}")
            raise
    
    def get_user_session_summary(self, user_id: int) -> Dict[str, Any]:
        """
        Get summary of all sessions for a user
        
        Args:
            user_id: User ID
            
        Returns:
            Dictionary with session summary
        """
        try:
            sessions = self.get_user_sessions(user_id, limit=1000)
            
            if not sessions:
                return {
                    'user_id': user_id,
                    'total_sessions': 0,
                    'completed_sessions': 0,
                    'active_sessions': 0,
                    'total_study_time': 0,
                    'average_performance': 0,
                }
            
            completed = [s for s in sessions if s.completed_at]
            active = [s for s in sessions if not s.completed_at]
            
            total_time = sum(s.duration_minutes or 0 for s in sessions)
            
            # Calculate average performance from completed sessions
            performance_scores = [
                s.performance_score for s in completed
                if s.performance_score is not None
            ]
            avg_performance = (
                sum(performance_scores) / len(performance_scores)
                if performance_scores else 0
            )
            
            return {
                'user_id': user_id,
                'total_sessions': len(sessions),
                'completed_sessions': len(completed),
                'active_sessions': len(active),
                'total_study_time': total_time,
                'average_performance': round(avg_performance, 2),
                'topics_studied': list(set(
                    topic
                    for s in sessions
                    for topic in (s.topics_covered or [])
                )),
            }
        except Exception as e:
            logger.error(f"Failed to get session summary for user {user_id}: {e}")
            raise
    
    def get_recent_sessions(
        self,
        user_id: int,
        days: int = 7,
        limit: int = 10
    ) -> List[StudySession]:
        """
        Get recent sessions within specified days
        
        Args:
            user_id: User ID
            days: Number of days to look back
            limit: Maximum number of sessions
            
        Returns:
            List of recent sessions
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            return self.db.query(StudySession)\
                .filter(
                    StudySession.user_id == user_id,
                    StudySession.created_at >= cutoff_date
                )\
                .order_by(desc(StudySession.created_at))\
                .limit(limit)\
                .all()
        except Exception as e:
            logger.error(f"Failed to get recent sessions for user {user_id}: {e}")
            raise
    
    def get_sessions_by_topic(
        self,
        user_id: int,
        topic: str
    ) -> List[StudySession]:
        """
        Get sessions covering a specific topic
        
        Args:
            user_id: User ID
            topic: Topic name
            
        Returns:
            List of sessions
        """
        try:
            return self.db.query(StudySession)\
                .filter(
                    StudySession.user_id == user_id,
                    StudySession.topics_covered.contains([topic])
                )\
                .order_by(desc(StudySession.created_at))\
                .all()
        except Exception as e:
            logger.error(f"Failed to get sessions by topic '{topic}' for user {user_id}: {e}")
            raise
    
    def delete_old_sessions(self, user_id: int, days: int = 90) -> int:
        """
        Delete sessions older than specified days
        
        Args:
            user_id: User ID
            days: Age threshold in days
            
        Returns:
            Number of sessions deleted
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            old_sessions = self.db.query(StudySession)\
                .filter(
                    StudySession.user_id == user_id,
                    StudySession.created_at < cutoff_date
                )\
                .all()
            
            count = 0
            for session in old_sessions:
                if self.delete(session.id):
                    count += 1
            
            logger.info(f"Deleted {count} old sessions for user {user_id}")
            return count
            
        except Exception as e:
            logger.error(f"Failed to delete old sessions for user {user_id}: {e}")
            raise
