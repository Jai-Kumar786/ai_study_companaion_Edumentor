"""
Database configuration settings
"""

from pydantic_settings import BaseSettings
from typing import Optional


class DatabaseSettings(BaseSettings):
    """Database configuration settings"""
    
    # Database connection
    DATABASE_URL: str = "postgresql://edumentor_user:edumentor_pass@localhost:5432/edumentor"
    
    # SQLAlchemy settings
    DATABASE_ECHO: bool = False  # Set to True for SQL query logging
    DATABASE_POOL_SIZE: int = 5
    DATABASE_MAX_OVERFLOW: int = 10
    DATABASE_POOL_TIMEOUT: int = 30
    DATABASE_POOL_RECYCLE: int = 3600
    
    # Connection settings
    DATABASE_CONNECT_TIMEOUT: int = 10
    DATABASE_COMMAND_TIMEOUT: int = 60
    
    # Migration settings
    ALEMBIC_CONFIG: str = "alembic.ini"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields in .env


# Global settings instance
settings = DatabaseSettings()


def get_database_url(async_driver: bool = False) -> str:
    """
    Get database URL with optional async driver
    
    Args:
        async_driver: If True, returns URL for async driver (asyncpg)
        
    Returns:
        Database URL string
    """
    url = settings.DATABASE_URL
    
    if async_driver:
        # Replace psycopg2 with asyncpg for async operations
        url = url.replace("postgresql://", "postgresql+asyncpg://")
    
    return url


def get_database_config() -> dict:
    """
    Get database configuration as dictionary
    
    Returns:
        Dictionary with database configuration
    """
    return {
        "url": settings.DATABASE_URL,
        "echo": settings.DATABASE_ECHO,
        "pool_size": settings.DATABASE_POOL_SIZE,
        "max_overflow": settings.DATABASE_MAX_OVERFLOW,
        "pool_timeout": settings.DATABASE_POOL_TIMEOUT,
        "pool_recycle": settings.DATABASE_POOL_RECYCLE,
    }
