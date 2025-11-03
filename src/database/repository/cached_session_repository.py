"""
Cached Session Repository - SessionRepository with Redis caching
"""

from typing import List
from sqlalchemy.orm import Session
import logging

from .session_repository import SessionRepository
from src.cache.cache_service import cache_service, cache_result, invalidate_cache, cache_key_for_session

logger = logging.getLogger(__name__)


class CachedSessionRepository(SessionRepository):
    """
    Session repository with Redis caching for improved performance.
    
    Caching Strategy:
    - GET operations: Cache for 5 minutes
    - LIST operations: Cache for 3 minutes (sessions change frequently)
    - CREATE/UPDATE: Invalidate related caches
    """
    
    def __init__(self, db: Session):
        super().__init__(db)
        self.cache_ttl_get = 300  # 5 minutes
        self.cache_ttl_list = 180  # 3 minutes
    
    @cache_result("session", ttl=300)
    def get(self, session_id: int):
        """Get session by ID with caching"""
        return super().get(session_id)
    
    @cache_result("session:sid", ttl=300)
    def get_by_session_id(self, session_id: str):
        """Get session by session_id with caching"""
        return super().get_by_session_id(session_id)
    
    @cache_result("sessions:user", ttl=180)
    def get_by_user_id(self, user_id: int, skip: int = 0, limit: int = 100) -> List:
        """Get user sessions with caching"""
        return super().get_by_user_id(user_id, skip, limit)
    
    @cache_result("sessions:active", ttl=180)
    def get_active_sessions(self, user_id: int) -> List:
        """Get active sessions with caching"""
        return super().get_active_sessions(user_id)
    
    @cache_result("sessions:recent", ttl=180)
    def get_recent_sessions(self, user_id: int, limit: int = 10) -> List:
        """Get recent sessions with caching"""
        return super().get_recent_sessions(user_id, limit)
    
    @invalidate_cache("session:*")
    @invalidate_cache("sessions:*")
    def create(self, session_data: dict):
        """Create session and invalidate caches"""
        logger.info(f"Creating session and invalidating caches")
        return super().create(session_data)
    
    @invalidate_cache("session:*")
    @invalidate_cache("sessions:*")
    def update(self, session_id: int, update_data: dict):
        """Update session and invalidate caches"""
        logger.info(f"Updating session {session_id}")
        return super().update(session_id, update_data)
    
    @invalidate_cache("session:*")
    @invalidate_cache("sessions:*")
    def complete_session(self, session_id: int, completion_data: dict):
        """Complete session and invalidate caches"""
        logger.info(f"Completing session {session_id}")
        return super().complete_session(session_id, completion_data)
    
    @invalidate_cache("session:*")
    @invalidate_cache("sessions:*")
    def update_metrics(self, session_id: int, metrics: dict):
        """Update session metrics and invalidate caches"""
        logger.info(f"Updating metrics for session {session_id}")
        return super().update_metrics(session_id, metrics)
    
    @invalidate_cache("session:*")
    @invalidate_cache("sessions:*")
    def delete(self, session_id: int) -> bool:
        """Delete session and invalidate caches"""
        logger.info(f"Deleting session {session_id}")
        return super().delete(session_id)
    
    def get_sessions_by_topic(self, user_id: int, topic: str) -> List:
        """
        Get sessions by topic with caching.
        Cache for 3 minutes.
        """
        cache_key = f"sessions:user:{user_id}:topic:{topic}"
        
        # Try cache first
        cached_sessions = cache_service.get(cache_key)
        if cached_sessions:
            logger.info(f"Cache HIT for sessions by topic: user {user_id}, topic {topic}")
            return cached_sessions
        
        # Get from database
        logger.info(f"Cache MISS for sessions by topic: user {user_id}, topic {topic}")
        sessions = super().get_sessions_by_topic(user_id, topic)
        
        # Cache the result
        cache_service.set(cache_key, sessions, ttl=self.cache_ttl_list)
        
        return sessions
    
    def get_session_statistics(self, user_id: int) -> dict:
        """
        Get session statistics with caching.
        Cache for 3 minutes.
        """
        cache_key = f"sessions:user:{user_id}:stats"
        
        # Try cache first
        cached_stats = cache_service.get(cache_key)
        if cached_stats:
            logger.info(f"Cache HIT for session statistics: user {user_id}")
            return cached_stats
        
        # Get from database
        logger.info(f"Cache MISS for session statistics: user {user_id}")
        stats = super().get_session_statistics(user_id)
        
        # Cache the result
        cache_service.set(cache_key, stats, ttl=self.cache_ttl_list)
        
        return stats
    
    def get_session_summary(self, user_id: int) -> dict:
        """
        Get session summary with caching.
        Cache for 3 minutes.
        """
        cache_key = f"sessions:user:{user_id}:summary"
        
        # Try cache first
        cached_summary = cache_service.get(cache_key)
        if cached_summary:
            logger.info(f"Cache HIT for session summary: user {user_id}")
            return cached_summary
        
        # Get from database
        logger.info(f"Cache MISS for session summary: user {user_id}")
        summary = super().get_session_summary(user_id)
        
        # Cache the result
        cache_service.set(cache_key, summary, ttl=self.cache_ttl_list)
        
        return summary
    
    def clear_session_cache(self, session_id: int):
        """Clear all cache entries for a specific session"""
        pattern = f"session:{session_id}*"
        deleted = cache_service.delete_pattern(pattern)
        logger.info(f"Cleared {deleted} cache entries for session {session_id}")
        return deleted
    
    def clear_user_session_caches(self, user_id: int):
        """Clear all session caches for a user"""
        pattern = f"sessions:user:{user_id}*"
        deleted = cache_service.delete_pattern(pattern)
        logger.info(f"Cleared {deleted} session cache entries for user {user_id}")
        return deleted
