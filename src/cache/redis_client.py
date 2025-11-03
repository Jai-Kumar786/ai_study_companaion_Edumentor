"""
Redis client configuration and connection management
"""

import redis
from typing import Optional
import logging
import os

logger = logging.getLogger(__name__)


class RedisClient:
    """Redis client wrapper with connection management"""
    
    def __init__(self):
        self._client: Optional[redis.Redis] = None
        self._host = os.getenv("REDIS_HOST", "localhost")
        self._port = int(os.getenv("REDIS_PORT", "6379"))
        self._password = os.getenv("REDIS_PASSWORD", "edumentor_redis_pass")
        self._db = int(os.getenv("REDIS_DB", "0"))
        self._decode_responses = True
    
    def connect(self) -> redis.Redis:
        """
        Establish connection to Redis server.
        Returns the Redis client instance.
        """
        if self._client is None:
            try:
                self._client = redis.Redis(
                    host=self._host,
                    port=self._port,
                    password=self._password,
                    db=self._db,
                    decode_responses=self._decode_responses,
                    socket_connect_timeout=5,
                    socket_timeout=5,
                    retry_on_timeout=True,
                    health_check_interval=30
                )
                
                # Test connection
                self._client.ping()
                logger.info(f"✅ Connected to Redis at {self._host}:{self._port}")
                
            except redis.ConnectionError as e:
                logger.error(f"❌ Failed to connect to Redis: {e}")
                self._client = None
                raise
            except Exception as e:
                logger.error(f"❌ Unexpected error connecting to Redis: {e}")
                self._client = None
                raise
        
        return self._client
    
    def get_client(self) -> Optional[redis.Redis]:
        """
        Get the Redis client instance.
        Creates connection if not already established.
        """
        if self._client is None:
            try:
                return self.connect()
            except Exception as e:
                logger.warning(f"Redis not available: {e}")
                return None
        
        # Test if connection is still alive
        try:
            self._client.ping()
            return self._client
        except (redis.ConnectionError, redis.TimeoutError):
            logger.warning("Redis connection lost, reconnecting...")
            self._client = None
            try:
                return self.connect()
            except Exception as e:
                logger.error(f"Failed to reconnect to Redis: {e}")
                return None
    
    def close(self):
        """Close Redis connection"""
        if self._client:
            try:
                self._client.close()
                logger.info("Redis connection closed")
            except Exception as e:
                logger.error(f"Error closing Redis connection: {e}")
            finally:
                self._client = None
    
    def is_connected(self) -> bool:
        """Check if Redis is connected and responsive"""
        try:
            if self._client:
                self._client.ping()
                return True
        except:
            pass
        return False
    
    def flush_db(self):
        """Flush current database (use with caution!)"""
        if self._client:
            try:
                self._client.flushdb()
                logger.info("Redis database flushed")
            except Exception as e:
                logger.error(f"Error flushing Redis database: {e}")
    
    def get_info(self) -> dict:
        """Get Redis server information"""
        if self._client:
            try:
                return self._client.info()
            except Exception as e:
                logger.error(f"Error getting Redis info: {e}")
                return {}
        return {}


# Global Redis client instance
redis_client = RedisClient()


def get_redis_client() -> Optional[redis.Redis]:
    """
    Dependency function to get Redis client.
    Returns None if Redis is not available (graceful degradation).
    """
    return redis_client.get_client()
