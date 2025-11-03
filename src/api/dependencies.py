"""
FastAPI dependencies for dependency injection
"""

from typing import Generator
from sqlalchemy.orm import Session
from src.database.database import SessionLocal
from src.database.repository import (
    ContentRepository,
    QuestionRepository,
    InteractionRepository
)
# Import cached repositories for better performance
from src.database.repository.cached_user_repository import CachedUserRepository
from src.database.repository.cached_session_repository import CachedSessionRepository
from src.database.repository.cached_analytics_repository import CachedAnalyticsRepository


def get_db() -> Generator[Session, None, None]:
    """
    Dependency to get database session.
    Yields a database session and ensures it's closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_user_repository(db: Session = None) -> CachedUserRepository:
    """Get CachedUserRepository instance with Redis caching"""
    if db is None:
        db = next(get_db())
    return CachedUserRepository(db)


def get_session_repository(db: Session = None) -> CachedSessionRepository:
    """Get CachedSessionRepository instance with Redis caching"""
    if db is None:
        db = next(get_db())
    return CachedSessionRepository(db)


def get_analytics_repository(db: Session = None) -> CachedAnalyticsRepository:
    """Get CachedAnalyticsRepository instance with Redis caching"""
    if db is None:
        db = next(get_db())
    return CachedAnalyticsRepository(db)


def get_content_repository(db: Session = None) -> ContentRepository:
    """Get ContentRepository instance"""
    if db is None:
        db = next(get_db())
    return ContentRepository(db)


def get_question_repository(db: Session = None) -> QuestionRepository:
    """Get QuestionRepository instance"""
    if db is None:
        db = next(get_db())
    return QuestionRepository(db)


def get_interaction_repository(db: Session = None) -> InteractionRepository:
    """Get InteractionRepository instance"""
    if db is None:
        db = next(get_db())
    return InteractionRepository(db)
