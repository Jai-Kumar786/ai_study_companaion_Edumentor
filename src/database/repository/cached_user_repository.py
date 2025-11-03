"""
Cached User Repository - UserRepository with Redis caching
"""

from typing import List, Optional
from sqlalchemy.orm import Session
import logging

from .user_repository import UserRepository
from src.cache.cache_service import cache_service, cache_result, invalidate_cache, cache_key_for_user

logger = logging.getLogger(__name__)


class CachedUserRepository(UserRepository):
    """
    User repository with Redis caching for improved performance.
    
    Caching Strategy:
    - GET operations: Cache for 10 minutes
    - LIST operations: Cache for 5 minutes
    - CREATE/UPDATE/DELETE: Invalidate related caches
    """
    
    def __init__(self, db: Session):
        super().__init__(db)
        self.cache_ttl_get = 600  # 10 minutes
        self.cache_ttl_list = 300  # 5 minutes
    
    @cache_result("user", ttl=600)
    def get(self, user_id: int):
        """Get user by ID with caching"""
        return super().get(user_id)
    
    @cache_result("user:username", ttl=600)
    def get_by_username(self, username: str):
        """Get user by username with caching"""
        return super().get_by_username(username)
    
    @cache_result("user:email", ttl=600)
    def get_by_email(self, email: str):
        """Get user by email with caching"""
        return super().get_by_email(email)
    
    @cache_result("users:active", ttl=300)
    def get_active_users(self, skip: int = 0, limit: int = 100) -> List:
        """Get active users with caching"""
        return super().get_active_users(skip, limit)
    
    @cache_result("users:all", ttl=300)
    def get_all(self, skip: int = 0, limit: int = 100) -> List:
        """Get all users with caching"""
        return super().get_all(skip, limit)
    
    @invalidate_cache("user:*")
    @invalidate_cache("users:*")
    def create_user(self, user_data: dict):
        """Create user and invalidate caches"""
        logger.info(f"Creating user and invalidating caches")
        return super().create_user(user_data)
    
    @invalidate_cache("user:*")
    @invalidate_cache("users:*")
    def update(self, user_id: int, update_data: dict):
        """Update user and invalidate caches"""
        logger.info(f"Updating user {user_id} and invalidating caches")
        return super().update(user_id, update_data)
    
    @invalidate_cache("user:*")
    @invalidate_cache("users:*")
    def delete(self, user_id: int) -> bool:
        """Delete user and invalidate caches"""
        logger.info(f"Deleting user {user_id} and invalidating caches")
        return super().delete(user_id)
    
    @invalidate_cache("user:*")
    def update_preferences(self, user_id: int, preferences: dict):
        """Update user preferences and invalidate user cache"""
        logger.info(f"Updating preferences for user {user_id}")
        return super().update_preferences(user_id, preferences)
    
    @invalidate_cache("user:*")
    def deactivate_user(self, user_id: int):
        """Deactivate user and invalidate caches"""
        logger.info(f"Deactivating user {user_id}")
        return super().deactivate_user(user_id)
    
    @invalidate_cache("user:*")
    def activate_user(self, user_id: int):
        """Activate user and invalidate caches"""
        logger.info(f"Activating user {user_id}")
        return super().activate_user(user_id)
    
    def get_user_statistics(self, user_id: int) -> dict:
        """
        Get user statistics with caching.
        Cache for 5 minutes since stats change frequently.
        """
        cache_key = cache_key_for_user(user_id, "stats")
        
        # Try cache first
        cached_stats = cache_service.get(cache_key)
        if cached_stats:
            logger.info(f"Cache HIT for user {user_id} statistics")
            return cached_stats
        
        # Get from database
        logger.info(f"Cache MISS for user {user_id} statistics")
        stats = super().get_user_statistics(user_id)
        
        # Cache the result
        cache_service.set(cache_key, stats, ttl=300)  # 5 minutes
        
        return stats
    
    def search_users(self, query: str, skip: int = 0, limit: int = 50) -> List:
        """
        Search users with caching.
        Cache search results for 5 minutes.
        """
        cache_key = f"users:search:{query}:{skip}:{limit}"
        
        # Try cache first
        cached_results = cache_service.get(cache_key)
        if cached_results:
            logger.info(f"Cache HIT for user search: {query}")
            return cached_results
        
        # Search in database
        logger.info(f"Cache MISS for user search: {query}")
        results = super().search_users(query, skip, limit)
        
        # Cache the results
        cache_service.set(cache_key, results, ttl=300)  # 5 minutes
        
        return results
    
    def clear_user_cache(self, user_id: int):
        """Clear all cache entries for a specific user"""
        pattern = f"user:{user_id}*"
        deleted = cache_service.delete_pattern(pattern)
        logger.info(f"Cleared {deleted} cache entries for user {user_id}")
        return deleted
    
    def clear_all_user_caches(self):
        """Clear all user-related caches"""
        patterns = ["user:*", "users:*"]
        total_deleted = 0
        
        for pattern in patterns:
            deleted = cache_service.delete_pattern(pattern)
            total_deleted += deleted
        
        logger.info(f"Cleared {total_deleted} user cache entries")
        return total_deleted
