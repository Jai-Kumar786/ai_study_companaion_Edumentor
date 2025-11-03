"""
SQLAlchemy database models
"""

from sqlalchemy import Column, Integer, String, Boolean, Float, Text, TIMESTAMP, ForeignKey, JSON, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from .database import Base


class User(Base):
    """User model for storing user information"""
    
    __tablename__ = "users"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # User credentials
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255))
    hashed_password = Column(String(255))
    
    # User status
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    
    # User preferences (stored as JSON)
    preferences = Column(JSON, default={})
    
    # Timestamps
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    last_login = Column(TIMESTAMP, nullable=True)
    
    # Relationships
    sessions = relationship("StudySession", back_populates="user", cascade="all, delete-orphan")
    analytics = relationship("UserAnalytics", back_populates="user", uselist=False, cascade="all, delete-orphan")
    content = relationship("Content", back_populates="user", cascade="all, delete-orphan")
    interactions = relationship("UserInteraction", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', email='{self.email}')>"


class StudySession(Base):
    """Study session model for tracking user study sessions"""
    
    __tablename__ = "study_sessions"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Session identification
    session_id = Column(String(255), unique=True, nullable=False, index=True)
    
    # Session content
    content_text = Column(Text)
    summary = Column(Text)
    questions = Column(JSON, default=[])  # List of questions generated
    
    # Session metrics
    duration_minutes = Column(Integer, default=0)
    topics_covered = Column(ARRAY(String), default=[])
    difficulty_level = Column(String(50))
    performance_score = Column(Float, default=0.0)
    
    # Additional session data
    session_data = Column(JSON, default={})
    
    # Timestamps
    created_at = Column(TIMESTAMP, server_default=func.now())
    completed_at = Column(TIMESTAMP, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="sessions")
    questions_detail = relationship("Question", back_populates="session", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<StudySession(id={self.id}, session_id='{self.session_id}', user_id={self.user_id})>"


class UserAnalytics(Base):
    """User analytics model for storing aggregated user statistics"""
    
    __tablename__ = "user_analytics"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key (one-to-one with User)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    
    # Aggregate metrics
    total_sessions = Column(Integer, default=0)
    total_study_hours = Column(Float, default=0.0)
    average_accuracy = Column(Float, default=0.0)
    
    # Learning progress
    topics_mastered = Column(ARRAY(String), default=[])
    weak_areas = Column(ARRAY(String), default=[])
    learning_velocity = Column(Float, default=1.0)
    consistency_score = Column(Float, default=0.0)
    
    # Detailed metrics (stored as JSON)
    metrics = Column(JSON, default={})
    
    # Timestamps
    last_updated = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="analytics")
    
    def __repr__(self):
        return f"<UserAnalytics(id={self.id}, user_id={self.user_id}, total_sessions={self.total_sessions})>"


class Content(Base):
    """Content model for storing user-uploaded or generated content"""
    
    __tablename__ = "content"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Content information
    title = Column(String(500))
    content_type = Column(String(50), index=True)  # 'text', 'pdf', 'video', 'url'
    content_text = Column(Text)
    content_url = Column(String(1000))
    
    # Content metadata (renamed to avoid SQLAlchemy conflict)
    content_metadata = Column(JSON, default={})
    tags = Column(ARRAY(String), default=[])
    
    # Content status
    is_processed = Column(Boolean, default=False)
    processing_status = Column(String(50), default="pending")
    
    # Timestamps
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="content")
    
    def __repr__(self):
        return f"<Content(id={self.id}, title='{self.title}', type='{self.content_type}')>"


class Question(Base):
    """Question model for storing individual questions and answers"""
    
    __tablename__ = "questions"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key
    session_id = Column(Integer, ForeignKey("study_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Question details
    question_text = Column(Text, nullable=False)
    question_type = Column(String(50))  # 'multiple_choice', 'short_answer', 'true_false', etc.
    difficulty = Column(String(50))  # 'easy', 'medium', 'hard'
    
    # Answer details
    correct_answer = Column(Text)
    user_answer = Column(Text)
    is_correct = Column(Boolean, nullable=True)
    
    # Question metadata
    time_taken_seconds = Column(Integer)
    confidence_score = Column(Float)
    hints_used = Column(Integer, default=0)
    
    # Additional data
    options = Column(JSON, default=[])  # For multiple choice questions
    explanation = Column(Text)
    
    # Timestamps
    created_at = Column(TIMESTAMP, server_default=func.now())
    answered_at = Column(TIMESTAMP, nullable=True)
    
    # Relationships
    session = relationship("StudySession", back_populates="questions_detail")
    
    def __repr__(self):
        return f"<Question(id={self.id}, type='{self.question_type}', difficulty='{self.difficulty}')>"


class UserInteraction(Base):
    """User interaction model for tracking all user activities"""
    
    __tablename__ = "user_interactions"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Interaction details
    interaction_type = Column(String(100), index=True)  # 'question_answered', 'content_viewed', 'session_started', etc.
    interaction_data = Column(JSON, default={})
    
    # Context
    session_id = Column(String(255), nullable=True)
    page = Column(String(100))
    
    # Timestamps
    timestamp = Column(TIMESTAMP, server_default=func.now(), index=True)
    
    # Relationships
    user = relationship("User", back_populates="interactions")
    
    def __repr__(self):
        return f"<UserInteraction(id={self.id}, type='{self.interaction_type}', user_id={self.user_id})>"


# Index definitions for better query performance
from sqlalchemy import Index

# Composite indexes for common queries
Index('idx_sessions_user_created', StudySession.user_id, StudySession.created_at)
Index('idx_questions_session_created', Question.session_id, Question.created_at)
Index('idx_interactions_user_timestamp', UserInteraction.user_id, UserInteraction.timestamp)
Index('idx_content_user_type', Content.user_id, Content.content_type)
