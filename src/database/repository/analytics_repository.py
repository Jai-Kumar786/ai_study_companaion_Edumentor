"""
Analytics repository for user analytics operations
"""

from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime
import logging

from ..models import UserAnalytics
from .base import BaseRepository

logger = logging.getLogger(__name__)


class AnalyticsRepository(BaseRepository[UserAnalytics]):
    """Repository for UserAnalytics model"""
    
    def __init__(self, db: Session):
        super().__init__(UserAnalytics, db)
    
    def get_by_user_id(self, user_id: int) -> Optional[UserAnalytics]:
        """Get analytics for a specific user"""
        try:
            return self.db.query(UserAnalytics)\
                .filter(UserAnalytics.user_id == user_id)\
                .first()
        except Exception as e:
            logger.error(f"Failed to get analytics for user {user_id}: {e}")
            raise
    
    def create_for_user(self, user_id: int) -> UserAnalytics:
        """Create analytics record for a user"""
        try:
            analytics = self.create({'user_id': user_id})
            logger.info(f"Created analytics for user {user_id}")
            return analytics
        except Exception as e:
            logger.error(f"Failed to create analytics for user {user_id}: {e}")
            raise
    
    def update_session_metrics(
        self,
        user_id: int,
        session_duration: float,
        accuracy: float
    ) -> Optional[UserAnalytics]:
        """Update analytics after a study session"""
        try:
            analytics = self.get_by_user_id(user_id)
            if not analytics:
                analytics = self.create_for_user(user_id)
            
            # Update metrics
            analytics.total_sessions += 1
            analytics.total_study_hours += session_duration / 60.0
            
            # Update average accuracy (weighted average)
            total_weight = analytics.total_sessions
            analytics.average_accuracy = (
                (analytics.average_accuracy * (total_weight - 1) + accuracy) / total_weight
            )
            
            self.db.commit()
            self.db.refresh(analytics)
            
            logger.info(f"Updated analytics for user {user_id}")
            return analytics
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update session metrics for user {user_id}: {e}")
            raise
    
    def update_learning_metrics(
        self,
        user_id: int,
        topics_mastered: Optional[list] = None,
        weak_areas: Optional[list] = None,
        learning_velocity: Optional[float] = None,
        consistency_score: Optional[float] = None
    ) -> Optional[UserAnalytics]:
        """Update learning progress metrics"""
        try:
            analytics = self.get_by_user_id(user_id)
            if not analytics:
                return None
            
            update_data = {}
            
            if topics_mastered is not None:
                update_data['topics_mastered'] = topics_mastered
            
            if weak_areas is not None:
                update_data['weak_areas'] = weak_areas
            
            if learning_velocity is not None:
                update_data['learning_velocity'] = learning_velocity
            
            if consistency_score is not None:
                update_data['consistency_score'] = consistency_score
            
            return self.update(analytics.id, update_data)
            
        except Exception as e:
            logger.error(f"Failed to update learning metrics for user {user_id}: {e}")
            raise
    
    def get_analytics_summary(self, user_id: int) -> Dict[str, Any]:
        """Get comprehensive analytics summary"""
        try:
            analytics = self.get_by_user_id(user_id)
            if not analytics:
                return {}
            
            return {
                'user_id': user_id,
                'total_sessions': analytics.total_sessions,
                'total_study_hours': round(analytics.total_study_hours, 2),
                'average_accuracy': round(analytics.average_accuracy * 100, 2),
                'topics_mastered': analytics.topics_mastered or [],
                'weak_areas': analytics.weak_areas or [],
                'learning_velocity': analytics.learning_velocity,
                'consistency_score': round(analytics.consistency_score * 100, 2),
                'last_updated': analytics.last_updated,
            }
        except Exception as e:
            logger.error(f"Failed to get analytics summary for user {user_id}: {e}")
            raise
