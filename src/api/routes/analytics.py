"""
Analytics API endpoints using repository pattern
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from src.database.schemas import UserAnalyticsCreate, UserAnalyticsUpdate, UserAnalyticsResponse
from src.database.repository import AnalyticsRepository, UserRepository
from src.api.dependencies import get_db

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.post("/user/{user_id}", response_model=UserAnalyticsResponse, status_code=status.HTTP_201_CREATED)
async def create_analytics_for_user(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Create analytics record for a user.
    Automatically initializes with default values.
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    analytics_repo = AnalyticsRepository(db)
    
    # Check if analytics already exists
    existing = analytics_repo.get_by_user_id(user_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Analytics already exists for this user"
        )
    
    try:
        analytics = analytics_repo.create_for_user(user_id)
        return analytics
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create analytics: {str(e)}"
        )


@router.get("/user/{user_id}", response_model=UserAnalyticsResponse)
async def get_user_analytics(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get analytics for a specific user"""
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    analytics_repo = AnalyticsRepository(db)
    analytics = analytics_repo.get_by_user_id(user_id)
    
    if not analytics:
        # Auto-create analytics if it doesn't exist
        try:
            analytics = analytics_repo.create_for_user(user_id)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create analytics: {str(e)}"
            )
    
    return analytics


@router.post("/user/{user_id}/session-metrics")
async def update_session_metrics(
    user_id: int,
    session_duration: int,
    accuracy: float,
    db: Session = Depends(get_db)
):
    """
    Update analytics with new session metrics.
    
    - **user_id**: User ID
    - **session_duration**: Session duration in minutes
    - **accuracy**: Session accuracy (0.0 to 1.0)
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    analytics_repo = AnalyticsRepository(db)
    
    try:
        analytics = analytics_repo.update_session_metrics(
            user_id,
            session_duration=session_duration,
            accuracy=accuracy
        )
        return {
            "user_id": user_id,
            "total_sessions": analytics.total_sessions,
            "total_study_hours": analytics.total_study_hours,
            "average_accuracy": analytics.average_accuracy,
            "updated_at": analytics.updated_at
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update session metrics: {str(e)}"
        )


@router.post("/user/{user_id}/learning-metrics")
async def update_learning_metrics(
    user_id: int,
    topics_mastered: Optional[List[str]] = None,
    weak_areas: Optional[List[str]] = None,
    learning_velocity: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """
    Update learning-specific metrics.
    
    - **user_id**: User ID
    - **topics_mastered**: List of mastered topics
    - **weak_areas**: List of areas needing improvement
    - **learning_velocity**: Learning speed metric
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    analytics_repo = AnalyticsRepository(db)
    
    try:
        analytics = analytics_repo.update_learning_metrics(
            user_id,
            topics_mastered=topics_mastered,
            weak_areas=weak_areas,
            learning_velocity=learning_velocity
        )
        return {
            "user_id": user_id,
            "topics_mastered": analytics.topics_mastered,
            "weak_areas": analytics.weak_areas,
            "learning_velocity": analytics.learning_velocity,
            "updated_at": analytics.updated_at
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update learning metrics: {str(e)}"
        )


@router.get("/user/{user_id}/summary")
async def get_analytics_summary(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Get comprehensive analytics summary for a user.
    
    Returns:
    - Session statistics
    - Learning progress
    - Performance metrics
    - Strengths and weaknesses
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    analytics_repo = AnalyticsRepository(db)
    
    try:
        summary = analytics_repo.get_analytics_summary(user_id)
        return summary
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get analytics summary: {str(e)}"
        )


@router.get("/user/{user_id}/trends")
async def get_learning_trends(
    user_id: int,
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Get learning trends over time.
    
    - **user_id**: User ID
    - **days**: Number of days to analyze
    
    Returns trend analysis including:
    - Performance over time
    - Study consistency
    - Topic progression
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    analytics_repo = AnalyticsRepository(db)
    
    try:
        analytics = analytics_repo.get_by_user_id(user_id)
        if not analytics:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analytics not found for user"
            )
        
        # Calculate trends
        trends = {
            "user_id": user_id,
            "period_days": days,
            "performance_trend": {
                "average_accuracy": analytics.average_accuracy,
                "trend": "improving" if analytics.average_accuracy > 0.7 else "stable",
                "total_sessions": analytics.total_sessions
            },
            "study_consistency": {
                "total_hours": analytics.total_study_hours,
                "average_session_duration": analytics.total_study_hours * 60 / max(analytics.total_sessions, 1),
                "consistency_score": min(analytics.total_sessions / days, 1.0) if days > 0 else 0
            },
            "topic_progression": {
                "topics_mastered": analytics.topics_mastered or [],
                "weak_areas": analytics.weak_areas or [],
                "learning_velocity": analytics.learning_velocity
            },
            "recommendations": []
        }
        
        # Add recommendations based on trends
        if analytics.average_accuracy < 0.6:
            trends["recommendations"].append("Focus on reviewing fundamental concepts")
        if analytics.total_sessions < days / 7:
            trends["recommendations"].append("Increase study frequency for better retention")
        if analytics.weak_areas:
            trends["recommendations"].append(f"Prioritize improvement in: {', '.join(analytics.weak_areas[:3])}")
        if not trends["recommendations"]:
            trends["recommendations"].append("Keep up the great work!")
        
        return trends
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get learning trends: {str(e)}"
        )


@router.get("/user/{user_id}/performance")
async def get_performance_metrics(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed performance metrics.
    
    Returns:
    - Accuracy statistics
    - Study time analysis
    - Progress indicators
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    analytics_repo = AnalyticsRepository(db)
    
    try:
        analytics = analytics_repo.get_by_user_id(user_id)
        if not analytics:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analytics not found for user"
            )
        
        performance = {
            "user_id": user_id,
            "accuracy_metrics": {
                "average_accuracy": analytics.average_accuracy,
                "performance_level": (
                    "excellent" if analytics.average_accuracy >= 0.9 else
                    "good" if analytics.average_accuracy >= 0.75 else
                    "fair" if analytics.average_accuracy >= 0.6 else
                    "needs_improvement"
                )
            },
            "study_time_metrics": {
                "total_hours": analytics.total_study_hours,
                "total_sessions": analytics.total_sessions,
                "average_session_hours": analytics.total_study_hours / max(analytics.total_sessions, 1)
            },
            "progress_indicators": {
                "topics_mastered_count": len(analytics.topics_mastered or []),
                "weak_areas_count": len(analytics.weak_areas or []),
                "learning_velocity": analytics.learning_velocity,
                "velocity_rating": (
                    "fast" if analytics.learning_velocity > 1.2 else
                    "normal" if analytics.learning_velocity >= 0.8 else
                    "slow"
                )
            }
        }
        
        return performance
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get performance metrics: {str(e)}"
        )


@router.delete("/user/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_analytics(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Delete analytics for a user"""
    analytics_repo = AnalyticsRepository(db)
    
    analytics = analytics_repo.get_by_user_id(user_id)
    if not analytics:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analytics not found"
        )
    
    try:
        analytics_repo.delete(analytics.id)
        return None
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete analytics: {str(e)}"
        )
