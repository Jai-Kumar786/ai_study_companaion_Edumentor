"""
Database package for AI Study Companion
Provides database models, CRUD operations, and connection management
"""

from .database import Base, engine, SessionLocal, get_db
from .models import User, StudySession, UserAnalytics, Content, Question, UserInteraction

__all__ = [
    "Base",
    "engine",
    "SessionLocal",
    "get_db",
    "User",
    "StudySession",
    "UserAnalytics",
    "Content",
    "Question",
    "UserInteraction",
]
