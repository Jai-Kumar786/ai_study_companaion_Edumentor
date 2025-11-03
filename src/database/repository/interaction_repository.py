"""
Interaction repository for user interaction tracking
"""

from typing import List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from datetime import datetime, timedelta
import logging

from ..models import UserInteraction
from .base import BaseRepository

logger = logging.getLogger(__name__)


class InteractionRepository(BaseRepository[UserInteraction]):
    """Repository for UserInteraction model"""
    
    def __init__(self, db: Session):
        super().__init__(UserInteraction, db)
    
    def track_interaction(
        self,
        user_id: int,
        interaction_type: str,
        interaction_data: Dict[str, Any],
        session_id: str = None,
        page: str = None
    ) -> UserInteraction:
        """Track a user interaction"""
        try:
            interaction = self.create({
                'user_id': user_id,
                'interaction_type': interaction_type,
                'interaction_data': interaction_data,
                'session_id': session_id,
                'page': page
            })
            logger.info(f"Tracked {interaction_type} interaction for user {user_id}")
            return interaction
        except Exception as e:
            logger.error(f"Failed to track interaction: {e}")
            raise
    
    def get_user_interactions(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[UserInteraction]:
        """Get all interactions for a user"""
        try:
            return self.db.query(UserInteraction)\
                .filter(UserInteraction.user_id == user_id)\
                .order_by(desc(UserInteraction.timestamp))\
                .offset(skip)\
                .limit(limit)\
                .all()
        except Exception as e:
            logger.error(f"Failed to get interactions for user {user_id}: {e}")
            raise
    
    def get_interactions_by_type(
        self,
        user_id: int,
        interaction_type: str
    ) -> List[UserInteraction]:
        """Get interactions of a specific type"""
        try:
            return self.db.query(UserInteraction)\
                .filter(
                    UserInteraction.user_id == user_id,
                    UserInteraction.interaction_type == interaction_type
                )\
                .order_by(desc(UserInteraction.timestamp))\
                .all()
        except Exception as e:
            logger.error(f"Failed to get interactions by type: {e}")
            raise
    
    def get_recent_interactions(
        self,
        user_id: int,
        hours: int = 24
    ) -> List[UserInteraction]:
        """Get recent interactions within specified hours"""
        try:
            cutoff_time = datetime.now() - timedelta(hours=hours)
            return self.db.query(UserInteraction)\
                .filter(
                    UserInteraction.user_id == user_id,
                    UserInteraction.timestamp >= cutoff_time
                )\
                .order_by(desc(UserInteraction.timestamp))\
                .all()
        except Exception as e:
            logger.error(f"Failed to get recent interactions: {e}")
            raise
    
    def get_interaction_summary(self, user_id: int) -> Dict[str, Any]:
        """Get summary of user interactions"""
        try:
            interactions = self.get_user_interactions(user_id, limit=1000)
            
            if not interactions:
                return {
                    'user_id': user_id,
                    'total_interactions': 0,
                    'by_type': {},
                    'by_page': {},
                    'recent_activity': []
                }
            
            # Count by type
            by_type = {}
            for interaction in interactions:
                i_type = interaction.interaction_type
                by_type[i_type] = by_type.get(i_type, 0) + 1
            
            # Count by page
            by_page = {}
            for interaction in interactions:
                page = interaction.page or 'unknown'
                by_page[page] = by_page.get(page, 0) + 1
            
            # Get recent activity (last 10)
            recent = interactions[:10]
            recent_activity = [
                {
                    'type': i.interaction_type,
                    'timestamp': i.timestamp,
                    'page': i.page
                }
                for i in recent
            ]
            
            return {
                'user_id': user_id,
                'total_interactions': len(interactions),
                'by_type': by_type,
                'by_page': by_page,
                'recent_activity': recent_activity,
                'first_interaction': interactions[-1].timestamp if interactions else None,
                'last_interaction': interactions[0].timestamp if interactions else None
            }
        except Exception as e:
            logger.error(f"Failed to get interaction summary: {e}")
            raise
    
    def delete_old_interactions(self, user_id: int, days: int = 90) -> int:
        """Delete interactions older than specified days"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            old_interactions = self.db.query(UserInteraction)\
                .filter(
                    UserInteraction.user_id == user_id,
                    UserInteraction.timestamp < cutoff_date
                )\
                .all()
            
            count = 0
            for interaction in old_interactions:
                if self.delete(interaction.id):
                    count += 1
            
            logger.info(f"Deleted {count} old interactions for user {user_id}")
            return count
            
        except Exception as e:
            logger.error(f"Failed to delete old interactions: {e}")
            raise
