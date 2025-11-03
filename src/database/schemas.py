"""
Pydantic schemas for request/response validation
"""

from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime


# ============================================================================
# User Schemas
# ============================================================================

class UserBase(BaseModel):
    """Base user schema"""
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """Schema for creating a new user"""
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    """Schema for updating user information"""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class UserInDB(UserBase):
    """Schema for user in database"""
    id: int
    is_active: bool
    is_superuser: bool
    preferences: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class UserResponse(UserBase):
    """Schema for user response (without sensitive data)"""
    id: int
    is_active: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# Study Session Schemas
# ============================================================================

class StudySessionBase(BaseModel):
    """Base study session schema"""
    content_text: Optional[str] = None
    summary: Optional[str] = None
    topics_covered: List[str] = []
    difficulty_level: Optional[str] = None


class StudySessionCreate(StudySessionBase):
    """Schema for creating a study session"""
    session_id: str
    user_id: int


class StudySessionUpdate(BaseModel):
    """Schema for updating a study session"""
    summary: Optional[str] = None
    questions: Optional[List[Dict[str, Any]]] = None
    duration_minutes: Optional[int] = None
    performance_score: Optional[float] = None
    completed_at: Optional[datetime] = None


class StudySessionInDB(StudySessionBase):
    """Schema for study session in database"""
    id: int
    user_id: int
    session_id: str
    questions: List[Dict[str, Any]]
    duration_minutes: int
    performance_score: float
    session_data: Dict[str, Any]
    created_at: datetime
    completed_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class StudySessionResponse(StudySessionBase):
    """Schema for study session response"""
    id: int
    session_id: str
    questions: List[Dict[str, Any]]
    duration_minutes: int
    performance_score: float
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# User Analytics Schemas
# ============================================================================

class UserAnalyticsBase(BaseModel):
    """Base user analytics schema"""
    total_sessions: int = 0
    total_study_hours: float = 0.0
    average_accuracy: float = 0.0


class UserAnalyticsCreate(UserAnalyticsBase):
    """Schema for creating user analytics"""
    user_id: int


class UserAnalyticsUpdate(BaseModel):
    """Schema for updating user analytics"""
    total_sessions: Optional[int] = None
    total_study_hours: Optional[float] = None
    average_accuracy: Optional[float] = None
    topics_mastered: Optional[List[str]] = None
    weak_areas: Optional[List[str]] = None
    learning_velocity: Optional[float] = None
    consistency_score: Optional[float] = None
    metrics: Optional[Dict[str, Any]] = None


class UserAnalyticsInDB(UserAnalyticsBase):
    """Schema for user analytics in database"""
    id: int
    user_id: int
    topics_mastered: List[str]
    weak_areas: List[str]
    learning_velocity: float
    consistency_score: float
    metrics: Dict[str, Any]
    last_updated: datetime
    
    model_config = ConfigDict(from_attributes=True)


class UserAnalyticsResponse(UserAnalyticsBase):
    """Schema for user analytics response"""
    topics_mastered: List[str]
    weak_areas: List[str]
    learning_velocity: float
    consistency_score: float
    metrics: Dict[str, Any]
    last_updated: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# Content Schemas
# ============================================================================

class ContentBase(BaseModel):
    """Base content schema"""
    title: Optional[str] = None
    content_type: str = Field(..., pattern="^(text|pdf|video|url)$")
    content_text: Optional[str] = None
    content_url: Optional[str] = None
    tags: List[str] = []


class ContentCreate(ContentBase):
    """Schema for creating content"""
    user_id: int


class ContentUpdate(BaseModel):
    """Schema for updating content"""
    title: Optional[str] = None
    content_text: Optional[str] = None
    tags: Optional[List[str]] = None
    is_processed: Optional[bool] = None
    processing_status: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class ContentInDB(ContentBase):
    """Schema for content in database"""
    id: int
    user_id: int
    metadata: Dict[str, Any]
    is_processed: bool
    processing_status: str
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class ContentResponse(ContentBase):
    """Schema for content response"""
    id: int
    is_processed: bool
    processing_status: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# Question Schemas
# ============================================================================

class QuestionBase(BaseModel):
    """Base question schema"""
    question_text: str
    question_type: str
    difficulty: Optional[str] = None
    correct_answer: Optional[str] = None


class QuestionCreate(QuestionBase):
    """Schema for creating a question"""
    session_id: int
    options: Optional[List[str]] = None
    explanation: Optional[str] = None


class QuestionUpdate(BaseModel):
    """Schema for updating a question"""
    user_answer: Optional[str] = None
    is_correct: Optional[bool] = None
    time_taken_seconds: Optional[int] = None
    confidence_score: Optional[float] = None
    hints_used: Optional[int] = None
    answered_at: Optional[datetime] = None


class QuestionInDB(QuestionBase):
    """Schema for question in database"""
    id: int
    session_id: int
    user_answer: Optional[str] = None
    is_correct: Optional[bool] = None
    time_taken_seconds: Optional[int] = None
    confidence_score: Optional[float] = None
    hints_used: int
    options: List[str]
    explanation: Optional[str] = None
    created_at: datetime
    answered_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class QuestionResponse(QuestionBase):
    """Schema for question response"""
    id: int
    is_correct: Optional[bool] = None
    time_taken_seconds: Optional[int] = None
    options: List[str]
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# User Interaction Schemas
# ============================================================================

class UserInteractionBase(BaseModel):
    """Base user interaction schema"""
    interaction_type: str
    interaction_data: Dict[str, Any] = {}
    session_id: Optional[str] = None
    page: Optional[str] = None


class UserInteractionCreate(UserInteractionBase):
    """Schema for creating a user interaction"""
    user_id: int


class UserInteractionUpdate(BaseModel):
    """Schema for updating a user interaction"""
    interaction_type: Optional[str] = None
    interaction_data: Optional[Dict[str, Any]] = None
    session_id: Optional[str] = None
    page: Optional[str] = None


class UserInteractionInDB(UserInteractionBase):
    """Schema for user interaction in database"""
    id: int
    user_id: int
    timestamp: datetime
    
    model_config = ConfigDict(from_attributes=True)


class UserInteractionResponse(UserInteractionBase):
    """Schema for user interaction response"""
    id: int
    timestamp: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# Pagination Schemas
# ============================================================================

class PaginationParams(BaseModel):
    """Schema for pagination parameters"""
    skip: int = Field(0, ge=0)
    limit: int = Field(100, ge=1, le=1000)


class PaginatedResponse(BaseModel):
    """Schema for paginated response"""
    items: List[Any]
    total: int
    skip: int
    limit: int
    has_more: bool
    
    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# Statistics Schemas
# ============================================================================

class SessionStatistics(BaseModel):
    """Schema for session statistics"""
    total_sessions: int
    total_duration_minutes: int
    average_performance: float
    topics_covered: List[str]
    recent_sessions: List[StudySessionResponse]


class UserStatistics(BaseModel):
    """Schema for comprehensive user statistics"""
    user_id: int
    username: str
    total_sessions: int
    total_study_hours: float
    average_accuracy: float
    topics_mastered: List[str]
    weak_areas: List[str]
    learning_velocity: float
    consistency_score: float
    recent_activity: List[UserInteractionResponse]
