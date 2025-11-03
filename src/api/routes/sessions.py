"""
Study Session API endpoints using repository pattern
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from src.database.schemas import StudySessionCreate, StudySessionUpdate, StudySessionResponse
from src.database.repository import SessionRepository, UserRepository
from src.api.dependencies import get_db

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("/", response_model=StudySessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    session_data: StudySessionCreate,
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Create a new study session.
    
    - **user_id**: ID of the user creating the session
    - **session_id**: Unique session identifier
    - **duration_minutes**: Session duration
    - **topics_covered**: List of topics covered
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    session_repo = SessionRepository(db)
    
    try:
        session = session_repo.create_session(session_data.dict(), user_id)
        return session
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create session: {str(e)}"
        )


@router.get("/{session_id}", response_model=StudySessionResponse)
async def get_session(
    session_id: int,
    db: Session = Depends(get_db)
):
    """Get session by ID"""
    session_repo = SessionRepository(db)
    session = session_repo.get(session_id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    return session


@router.get("/user/{user_id}", response_model=List[StudySessionResponse])
async def get_user_sessions(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get all sessions for a specific user.
    
    - **user_id**: User ID
    - **skip**: Number of records to skip
    - **limit**: Maximum number of records to return
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    session_repo = SessionRepository(db)
    
    try:
        sessions = session_repo.get_user_sessions(user_id, skip=skip, limit=limit)
        return sessions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get sessions: {str(e)}"
        )


@router.get("/session-id/{session_id_str}", response_model=StudySessionResponse)
async def get_session_by_session_id(
    session_id_str: str,
    db: Session = Depends(get_db)
):
    """Get session by session_id string"""
    session_repo = SessionRepository(db)
    session = session_repo.get_by_session_id(session_id_str)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    return session


@router.post("/{session_id}/complete", response_model=StudySessionResponse)
async def complete_session(
    session_id: int,
    performance_score: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """
    Mark a session as completed.
    
    - **session_id**: Session ID
    - **performance_score**: Optional performance score (0.0 to 1.0)
    """
    session_repo = SessionRepository(db)
    
    session = session_repo.get(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    if session.completed_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Session already completed"
        )
    
    try:
        completed_session = session_repo.complete_session(session_id, performance_score)
        return completed_session
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to complete session: {str(e)}"
        )


@router.put("/{session_id}/metrics", response_model=StudySessionResponse)
async def update_session_metrics(
    session_id: int,
    duration_minutes: Optional[int] = None,
    performance_score: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """
    Update session metrics.
    
    - **session_id**: Session ID
    - **duration_minutes**: Updated duration
    - **performance_score**: Updated performance score
    """
    session_repo = SessionRepository(db)
    
    session = session_repo.get(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    try:
        updated_session = session_repo.update_session_metrics(
            session_id,
            duration_minutes=duration_minutes,
            performance_score=performance_score
        )
        return updated_session
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update metrics: {str(e)}"
        )


@router.get("/user/{user_id}/active", response_model=List[StudySessionResponse])
async def get_active_sessions(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get all active (not completed) sessions for a user"""
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    session_repo = SessionRepository(db)
    
    try:
        sessions = session_repo.get_active_sessions(user_id)
        return sessions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get active sessions: {str(e)}"
        )


@router.get("/user/{user_id}/recent", response_model=List[StudySessionResponse])
async def get_recent_sessions(
    user_id: int,
    days: int = 7,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Get recent sessions for a user.
    
    - **user_id**: User ID
    - **days**: Number of days to look back
    - **limit**: Maximum number of sessions to return
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    session_repo = SessionRepository(db)
    
    try:
        sessions = session_repo.get_recent_sessions(user_id, days=days, limit=limit)
        return sessions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get recent sessions: {str(e)}"
        )


@router.get("/user/{user_id}/by-topic/{topic}", response_model=List[StudySessionResponse])
async def get_sessions_by_topic(
    user_id: int,
    topic: str,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get sessions filtered by topic.
    
    - **user_id**: User ID
    - **topic**: Topic to filter by
    - **skip**: Number of records to skip
    - **limit**: Maximum number of records to return
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    session_repo = SessionRepository(db)
    
    try:
        sessions = session_repo.get_sessions_by_topic(user_id, topic, skip=skip, limit=limit)
        return sessions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get sessions by topic: {str(e)}"
        )


@router.get("/user/{user_id}/statistics")
async def get_session_statistics(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Get session statistics for a user.
    
    Returns aggregated statistics including:
    - Total sessions
    - Total study time
    - Average performance
    - Topics covered
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    session_repo = SessionRepository(db)
    
    try:
        stats = session_repo.get_session_statistics(user_id)
        return stats
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get statistics: {str(e)}"
        )


@router.get("/user/{user_id}/summary")
async def get_user_session_summary(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Get comprehensive session summary for a user.
    
    Includes:
    - Total sessions
    - Completed sessions
    - Active sessions
    - Total study hours
    - Average session duration
    - Performance metrics
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    session_repo = SessionRepository(db)
    
    try:
        summary = session_repo.get_user_session_summary(user_id)
        return summary
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get summary: {str(e)}"
        )


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(
    session_id: int,
    db: Session = Depends(get_db)
):
    """Delete a session"""
    session_repo = SessionRepository(db)
    
    session = session_repo.get(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    try:
        session_repo.delete(session_id)
        return None
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete session: {str(e)}"
        )


@router.delete("/user/{user_id}/cleanup")
async def cleanup_old_sessions(
    user_id: int,
    days: int = 90,
    db: Session = Depends(get_db)
):
    """
    Clean up old sessions for a user.
    
    - **user_id**: User ID
    - **days**: Delete sessions older than this many days
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    session_repo = SessionRepository(db)
    
    try:
        deleted_count = session_repo.cleanup_old_sessions(user_id, days=days)
        return {
            "user_id": user_id,
            "deleted_sessions": deleted_count,
            "days_threshold": days
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cleanup sessions: {str(e)}"
        )
