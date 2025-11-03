"""
Cache service with decorators for easy caching
"""

import json
import logging
from typing import Optional, Any, Callable
from functools import wraps
import hashlib
from datetime import timedelta

from .redis_client import get_redis_client

logger = logging.getLogger(__name__)


class CacheService:
    """Service for caching data with Redis"""
    
    def __init__(self):
        self.default_ttl = 300  # 5 minutes default
        self.prefix = "edumentor:"
    
    def _get_client(self):
        """Get Redis client with error handling"""
        return get_redis_client()
    
    def _make_key(self, key: str) -> str:
        """Create prefixed cache key"""
        return f"{self.prefix}{key}"
    
    def _serialize(self, value: Any) -> str:
        """Serialize value to JSON string"""
        try:
            # Handle SQLAlchemy models
            if hasattr(value, '__dict__') and hasattr(value, '__table__'):
                # Convert SQLAlchemy model to dict
                from sqlalchemy.inspection import inspect
                return json.dumps({c.key: getattr(value, c.key) 
                                 for c in inspect(value).mapper.column_attrs}, default=str)
            # Handle lists of SQLAlchemy models
            elif isinstance(value, list) and value and hasattr(value[0], '__dict__') and hasattr(value[0], '__table__'):
                from sqlalchemy.inspection import inspect
                return json.dumps([{c.key: getattr(item, c.key) 
                                  for c in inspect(item).mapper.column_attrs} 
                                 for item in value], default=str)
            else:
                return json.dumps(value, default=str)
        except Exception as e:
            logger.error(f"Serialization error: {e}")
            return json.dumps(str(value))
    
    def _deserialize(self, value: str) -> Any:
        """Deserialize JSON string to value"""
        try:
            return json.loads(value)
        except Exception as e:
            logger.error(f"Deserialization error: {e}")
            return value
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.
        Returns None if key doesn't exist or Redis is unavailable.
        """
        client = self._get_client()
        if not client:
            return None
        
        try:
            cache_key = self._make_key(key)
            value = client.get(cache_key)
            
            if value:
                logger.debug(f"Cache HIT: {key}")
                return self._deserialize(value)
            else:
                logger.debug(f"Cache MISS: {key}")
                return None
                
        except Exception as e:
            logger.error(f"Cache get error for key '{key}': {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """
        Set value in cache with optional TTL (time-to-live) in seconds.
        Returns True if successful, False otherwise.
        """
        client = self._get_client()
        if not client:
            return False
        
        try:
            cache_key = self._make_key(key)
            serialized_value = self._serialize(value)
            ttl = ttl or self.default_ttl
            
            client.setex(cache_key, ttl, serialized_value)
            logger.debug(f"Cache SET: {key} (TTL: {ttl}s)")
            return True
            
        except Exception as e:
            logger.error(f"Cache set error for key '{key}': {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """
        Delete key from cache.
        Returns True if successful, False otherwise.
        """
        client = self._get_client()
        if not client:
            return False
        
        try:
            cache_key = self._make_key(key)
            client.delete(cache_key)
            logger.debug(f"Cache DELETE: {key}")
            return True
            
        except Exception as e:
            logger.error(f"Cache delete error for key '{key}': {e}")
            return False
    
    def delete_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching pattern.
        Returns number of keys deleted.
        """
        client = self._get_client()
        if not client:
            return 0
        
        try:
            cache_pattern = self._make_key(pattern)
            keys = client.keys(cache_pattern)
            
            if keys:
                deleted = client.delete(*keys)
                logger.debug(f"Cache DELETE PATTERN: {pattern} ({deleted} keys)")
                return deleted
            
            return 0
            
        except Exception as e:
            logger.error(f"Cache delete pattern error for '{pattern}': {e}")
            return 0
    
    def exists(self, key: str) -> bool:
        """Check if key exists in cache"""
        client = self._get_client()
        if not client:
            return False
        
        try:
            cache_key = self._make_key(key)
            return bool(client.exists(cache_key))
        except Exception as e:
            logger.error(f"Cache exists error for key '{key}': {e}")
            return False
    
    def get_ttl(self, key: str) -> Optional[int]:
        """Get remaining TTL for key in seconds"""
        client = self._get_client()
        if not client:
            return None
        
        try:
            cache_key = self._make_key(key)
            ttl = client.ttl(cache_key)
            return ttl if ttl > 0 else None
        except Exception as e:
            logger.error(f"Cache TTL error for key '{key}': {e}")
            return None
    
    def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """Increment counter"""
        client = self._get_client()
        if not client:
            return None
        
        try:
            cache_key = self._make_key(key)
            return client.incrby(cache_key, amount)
        except Exception as e:
            logger.error(f"Cache increment error for key '{key}': {e}")
            return None
    
    def clear_all(self) -> bool:
        """Clear all cache keys with our prefix"""
        return self.delete_pattern("*") > 0
    
    def get_stats(self) -> dict:
        """Get cache statistics"""
        client = self._get_client()
        if not client:
            return {"status": "unavailable"}
        
        try:
            info = client.info()
            pattern = self._make_key("*")
            keys = client.keys(pattern)
            
            return {
                "status": "connected",
                "total_keys": len(keys),
                "used_memory": info.get("used_memory_human", "N/A"),
                "connected_clients": info.get("connected_clients", 0),
                "uptime_seconds": info.get("uptime_in_seconds", 0),
                "hit_rate": self._calculate_hit_rate(info)
            }
        except Exception as e:
            logger.error(f"Error getting cache stats: {e}")
            return {"status": "error", "error": str(e)}
    
    def _calculate_hit_rate(self, info: dict) -> float:
        """Calculate cache hit rate"""
        hits = info.get("keyspace_hits", 0)
        misses = info.get("keyspace_misses", 0)
        total = hits + misses
        
        if total == 0:
            return 0.0
        
        return round((hits / total) * 100, 2)


# Global cache service instance
cache_service = CacheService()


def cache_result(key_prefix: str, ttl: int = 300):
    """
    Decorator to cache function results.
    
    Args:
        key_prefix: Prefix for cache key
        ttl: Time-to-live in seconds (default: 300 = 5 minutes)
    
    Usage:
        @cache_result("user", ttl=600)
        def get_user(user_id: int):
            return user_repo.get(user_id)
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key from function arguments
            key_parts = [key_prefix]
            
            # Skip first argument if it's 'self' (for class methods)
            args_to_process = args[1:] if args and hasattr(args[0], '__class__') else args
            
            # Add positional arguments
            for arg in args_to_process:
                if isinstance(arg, (int, str)):
                    key_parts.append(str(arg))
            
            # Add keyword arguments
            for k, v in sorted(kwargs.items()):
                if isinstance(v, (int, str, bool)):
                    key_parts.append(f"{k}:{v}")
            
            cache_key = ":".join(key_parts)
            
            # Try to get from cache
            cached_value = cache_service.get(cache_key)
            if cached_value is not None:
                logger.info(f"Cache HIT for {cache_key}")
                return cached_value
            
            # Execute function
            logger.info(f"Cache MISS for {cache_key}, executing function")
            result = func(*args, **kwargs)
            
            # Cache the result
            if result is not None:
                cache_service.set(cache_key, result, ttl=ttl)
            
            return result
        
        return wrapper
    return decorator


def invalidate_cache(pattern: str):
    """
    Decorator to invalidate cache after function execution.
    
    Args:
        pattern: Pattern to match cache keys for deletion
    
    Usage:
        @invalidate_cache("user:*")
        def update_user(user_id: int, data: dict):
            return user_repo.update(user_id, data)
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Execute function first
            result = func(*args, **kwargs)
            
            # Invalidate cache
            deleted = cache_service.delete_pattern(pattern)
            if deleted > 0:
                logger.info(f"Invalidated {deleted} cache keys matching '{pattern}'")
            
            return result
        
        return wrapper
    return decorator


def cache_key_for_user(user_id: int, suffix: str = "") -> str:
    """Generate cache key for user-related data"""
    key = f"user:{user_id}"
    if suffix:
        key += f":{suffix}"
    return key


def cache_key_for_session(session_id: int, suffix: str = "") -> str:
    """Generate cache key for session-related data"""
    key = f"session:{session_id}"
    if suffix:
        key += f":{suffix}"
    return key


def cache_key_for_analytics(user_id: int, suffix: str = "") -> str:
    """Generate cache key for analytics data"""
    key = f"analytics:{user_id}"
    if suffix:
        key += f":{suffix}"
    return key
