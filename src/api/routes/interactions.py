"""
User Interaction API endpoints using repository pattern
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from src.database.schemas import UserInteractionCreate, UserInteractionUpdate, UserInteractionResponse
from src.database.repository import InteractionRepository, UserRepository
from src.api.dependencies import get_db

router = APIRouter(prefix="/interactions", tags=["interactions"])


@router.post("/", response_model=UserInteractionResponse, status_code=status.HTTP_201_CREATED)
async def create_interaction(
    interaction_data: UserInteractionCreate,
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Track a new user interaction.
    
    - **user_id**: ID of the user
    - **interaction_type**: Type of interaction (view, click, search, etc.)
    - **interaction_data**: JSON data about the interaction
    - **content_id**: Optional related content ID
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    interaction_repo = InteractionRepository(db)
    
    try:
        interaction = interaction_repo.create(interaction_data.dict())
        return interaction
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create interaction: {str(e)}"
        )


@router.get("/{interaction_id}", response_model=UserInteractionResponse)
async def get_interaction(
    interaction_id: int,
    db: Session = Depends(get_db)
):
    """Get interaction by ID"""
    interaction_repo = InteractionRepository(db)
    interaction = interaction_repo.get(interaction_id)
    
    if not interaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interaction not found"
        )
    
    return interaction


@router.get("/user/{user_id}", response_model=List[UserInteractionResponse])
async def get_user_interactions(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    interaction_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get all interactions for a specific user.
    
    - **user_id**: User ID
    - **skip**: Number of records to skip
    - **limit**: Maximum number of records to return
    - **interaction_type**: Optional filter by interaction type
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    interaction_repo = InteractionRepository(db)
    
    try:
        if interaction_type:
            interactions = interaction_repo.get_by_type(user_id, interaction_type, skip=skip, limit=limit)
        else:
            interactions = interaction_repo.get_user_interactions(user_id, skip=skip, limit=limit)
        return interactions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get interactions: {str(e)}"
        )


@router.get("/user/{user_id}/recent", response_model=List[UserInteractionResponse])
async def get_recent_interactions(
    user_id: int,
    hours: int = 24,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get recent interactions for a user.
    
    - **user_id**: User ID
    - **hours**: Number of hours to look back
    - **limit**: Maximum number of interactions to return
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    interaction_repo = InteractionRepository(db)
    
    try:
        interactions = interaction_repo.get_recent_interactions(user_id, hours=hours, limit=limit)
        return interactions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get recent interactions: {str(e)}"
        )


@router.get("/user/{user_id}/by-type/{interaction_type}", response_model=List[UserInteractionResponse])
async def get_interactions_by_type(
    user_id: int,
    interaction_type: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get interactions filtered by type.
    
    - **user_id**: User ID
    - **interaction_type**: Type of interaction (view, click, search, etc.)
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
    
    interaction_repo = InteractionRepository(db)
    
    try:
        interactions = interaction_repo.get_by_type(user_id, interaction_type, skip=skip, limit=limit)
        return interactions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get interactions: {str(e)}"
        )


@router.get("/user/{user_id}/summary")
async def get_interaction_summary(
    user_id: int,
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Get interaction summary for a user.
    
    - **user_id**: User ID
    - **days**: Number of days to analyze
    
    Returns:
    - Total interactions
    - Interactions by type
    - Most active times
    - Engagement metrics
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    interaction_repo = InteractionRepository(db)
    
    try:
        summary = interaction_repo.get_interaction_summary(user_id, days=days)
        return summary
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get summary: {str(e)}"
        )


@router.get("/user/{user_id}/engagement-metrics")
async def get_engagement_metrics(
    user_id: int,
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Get detailed engagement metrics for a user.
    
    - **user_id**: User ID
    - **days**: Number of days to analyze
    
    Returns:
    - Daily interaction counts
    - Peak activity times
    - Interaction patterns
    - Engagement score
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    interaction_repo = InteractionRepository(db)
    
    try:
        from sqlalchemy import func
        from src.database.models import UserInteraction
        
        # Get interactions for the period
        since_date = datetime.now() - timedelta(days=days)
        interactions = db.query(UserInteraction).filter(
            UserInteraction.user_id == user_id,
            UserInteraction.created_at >= since_date
        ).all()
        
        if not interactions:
            return {
                "user_id": user_id,
                "period_days": days,
                "message": "No interactions found for this period"
            }
        
        # Calculate metrics
        total_interactions = len(interactions)
        interactions_per_day = total_interactions / days
        
        # Interactions by type
        type_counts = {}
        for interaction in interactions:
            itype = interaction.interaction_type
            type_counts[itype] = type_counts.get(itype, 0) + 1
        
        # Peak activity hours
        hour_counts = {}
        for interaction in interactions:
            hour = interaction.created_at.hour
            hour_counts[hour] = hour_counts.get(hour, 0) + 1
        
        peak_hours = sorted(hour_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        
        # Engagement score (0-100)
        # Based on frequency and variety of interactions
        frequency_score = min(interactions_per_day * 10, 50)  # Max 50 points
        variety_score = min(len(type_counts) * 10, 50)  # Max 50 points
        engagement_score = frequency_score + variety_score
        
        return {
            "user_id": user_id,
            "period_days": days,
            "total_interactions": total_interactions,
            "interactions_per_day": round(interactions_per_day, 2),
            "interactions_by_type": type_counts,
            "peak_activity_hours": [
                {"hour": hour, "count": count} for hour, count in peak_hours
            ],
            "engagement_score": round(engagement_score, 2),
            "engagement_level": (
                "very_high" if engagement_score >= 80 else
                "high" if engagement_score >= 60 else
                "moderate" if engagement_score >= 40 else
                "low"
            ),
            "insights": [
                f"Most active during hour {peak_hours[0][0]}" if peak_hours else "No clear peak activity time",
                f"Primary interaction type: {max(type_counts, key=type_counts.get)}" if type_counts else "No dominant interaction type",
                f"Engagement level: {engagement_score:.0f}/100"
            ]
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get engagement metrics: {str(e)}"
        )


@router.get("/user/{user_id}/content-interactions")
async def get_content_interactions(
    user_id: int,
    content_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get interactions related to content.
    
    - **user_id**: User ID
    - **content_id**: Optional specific content ID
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
    
    try:
        from src.database.models import UserInteraction
        
        query = db.query(UserInteraction).filter(
            UserInteraction.user_id == user_id,
            UserInteraction.content_id.isnot(None)
        )
        
        if content_id:
            query = query.filter(UserInteraction.content_id == content_id)
        
        interactions = query.offset(skip).limit(limit).all()
        
        return {
            "user_id": user_id,
            "content_id": content_id,
            "total_interactions": len(interactions),
            "interactions": [
                {
                    "id": i.id,
                    "interaction_type": i.interaction_type,
                    "content_id": i.content_id,
                    "created_at": i.created_at,
                    "interaction_data": i.interaction_data
                }
                for i in interactions
            ]
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get content interactions: {str(e)}"
        )


@router.put("/{interaction_id}", response_model=UserInteractionResponse)
async def update_interaction(
    interaction_id: int,
    interaction_data: UserInteractionUpdate,
    db: Session = Depends(get_db)
):
    """Update interaction information"""
    interaction_repo = InteractionRepository(db)
    
    interaction = interaction_repo.get(interaction_id)
    if not interaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interaction not found"
        )
    
    try:
        updated_interaction = interaction_repo.update(interaction_id, interaction_data.dict(exclude_unset=True))
        return updated_interaction
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update interaction: {str(e)}"
        )


@router.delete("/{interaction_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_interaction(
    interaction_id: int,
    db: Session = Depends(get_db)
):
    """Delete an interaction"""
    interaction_repo = InteractionRepository(db)
    
    interaction = interaction_repo.get(interaction_id)
    if not interaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interaction not found"
        )
    
    try:
        interaction_repo.delete(interaction_id)
        return None
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete interaction: {str(e)}"
        )


@router.delete("/user/{user_id}/cleanup")
async def cleanup_old_interactions(
    user_id: int,
    days: int = 90,
    db: Session = Depends(get_db)
):
    """
    Clean up old interactions for a user.
    
    - **user_id**: User ID
    - **days**: Delete interactions older than this many days
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    try:
        from src.database.models import UserInteraction
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        deleted_count = db.query(UserInteraction).filter(
            UserInteraction.user_id == user_id,
            UserInteraction.created_at < cutoff_date
        ).delete()
        
        db.commit()
        
        return {
            "user_id": user_id,
            "deleted_interactions": deleted_count,
            "days_threshold": days,
            "cutoff_date": cutoff_date.isoformat()
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cleanup interactions: {str(e)}"
        )


@router.get("/statistics/global")
async def get_global_interaction_statistics(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Get global interaction statistics across all users.
    
    - **days**: Number of days to analyze
    
    Returns platform-wide interaction metrics.
    """
    try:
        from sqlalchemy import func
        from src.database.models import UserInteraction
        
        since_date = datetime.now() - timedelta(days=days)
        
        # Total interactions
        total_interactions = db.query(func.count(UserInteraction.id)).filter(
            UserInteraction.created_at >= since_date
        ).scalar()
        
        # Unique users
        unique_users = db.query(func.count(func.distinct(UserInteraction.user_id))).filter(
            UserInteraction.created_at >= since_date
        ).scalar()
        
        # Interactions by type
        type_stats = db.query(
            UserInteraction.interaction_type,
            func.count(UserInteraction.id).label('count')
        ).filter(
            UserInteraction.created_at >= since_date
        ).group_by(UserInteraction.interaction_type).all()
        
        return {
            "period_days": days,
            "total_interactions": total_interactions,
            "unique_users": unique_users,
            "interactions_per_user": round(total_interactions / unique_users, 2) if unique_users > 0 else 0,
            "interactions_by_type": [
                {"type": stat[0], "count": stat[1]}
                for stat in type_stats
            ],
            "platform_activity": (
                "very_active" if total_interactions > 10000 else
                "active" if total_interactions > 1000 else
                "moderate" if total_interactions > 100 else
                "low"
            )
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get global statistics: {str(e)}"
        )
