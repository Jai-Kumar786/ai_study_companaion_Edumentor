"""
Cached Analytics Repository - AnalyticsRepository with Redis caching
"""

from sqlalchemy.orm import Session
import logging

from .analytics_repository import AnalyticsRepository
from src.cache.cache_service import cache_service, cache_result, invalidate_cache, cache_key_for_analytics

logger = logging.getLogger(__name__)


class CachedAnalyticsRepository(AnalyticsRepository):
    """
    Analytics repository with Redis caching for improved performance.
    
    Caching Strategy:
    - GET operations: Cache for 5 minutes (analytics change frequently)
    - Summary/Stats: Cache for 3 minutes
    - UPDATE operations: Invalidate related caches
    """
    
    def __init__(self, db: Session):
        super().__init__(db)
        self.cache_ttl_get = 300  # 5 minutes
        self.cache_ttl_summary = 180  # 3 minutes
    
    @cache_result("analytics:user", ttl=300)
    def get_by_user_id(self, user_id: int):
        """Get analytics by user ID with caching"""
        return super().get_by_user_id(user_id)
    
    @invalidate_cache("analytics:*")
    def create_for_user(self, user_id: int):
        """Create analytics and invalidate caches"""
        logger.info(f"Creating analytics for user {user_id}")
        return super().create_for_user(user_id)
    
    @invalidate_cache("analytics:*")
    def update_session_metrics(self, user_id: int, session_duration: int, accuracy: float):
        """Update session metrics and invalidate caches"""
        logger.info(f"Updating session metrics for user {user_id}")
        return super().update_session_metrics(user_id, session_duration, accuracy)
    
    @invalidate_cache("analytics:*")
    def update_learning_metrics(self, user_id: int, topics_mastered=None, weak_areas=None, learning_velocity=None):
        """Update learning metrics and invalidate caches"""
        logger.info(f"Updating learning metrics for user {user_id}")
        return super().update_learning_metrics(user_id, topics_mastered, weak_areas, learning_velocity)
    
    def get_analytics_summary(self, user_id: int) -> dict:
        """
        Get analytics summary with caching.
        Cache for 3 minutes since summaries are computed.
        """
        cache_key = cache_key_for_analytics(user_id, "summary")
        
        # Try cache first
        cached_summary = cache_service.get(cache_key)
        if cached_summary:
            logger.info(f"Cache HIT for analytics summary: user {user_id}")
            return cached_summary
        
        # Get from database
        logger.info(f"Cache MISS for analytics summary: user {user_id}")
        summary = super().get_analytics_summary(user_id)
        
        # Cache the result
        cache_service.set(cache_key, summary, ttl=self.cache_ttl_summary)
        
        return summary
    
    def clear_analytics_cache(self, user_id: int):
        """Clear all cache entries for user analytics"""
        pattern = f"analytics:{user_id}*"
        deleted = cache_service.delete_pattern(pattern)
        logger.info(f"Cleared {deleted} analytics cache entries for user {user_id}")
        return deleted
