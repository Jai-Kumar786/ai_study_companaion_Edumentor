"""
Content API endpoints using repository pattern
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from src.database.schemas import ContentCreate, ContentUpdate, ContentResponse
from src.database.repository import ContentRepository, UserRepository
from src.api.dependencies import get_db

router = APIRouter(prefix="/content", tags=["content"])


@router.post("/", response_model=ContentResponse, status_code=status.HTTP_201_CREATED)
async def create_content(
    content_data: ContentCreate,
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Create new content.
    
    - **user_id**: ID of the user creating the content
    - **title**: Content title
    - **content_text**: The actual content
    - **content_type**: Type of content (text, pdf, video, etc.)
    - **tags**: Optional list of tags
    """
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    content_repo = ContentRepository(db)
    
    try:
        content = content_repo.create(content_data.dict())
        return content
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create content: {str(e)}"
        )


@router.get("/{content_id}", response_model=ContentResponse)
async def get_content(
    content_id: int,
    db: Session = Depends(get_db)
):
    """Get content by ID"""
    content_repo = ContentRepository(db)
    content = content_repo.get(content_id)
    
    if not content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Content not found"
        )
    
    return content


@router.get("/", response_model=List[ContentResponse])
async def list_content(
    skip: int = 0,
    limit: int = 100,
    content_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    List content with optional filtering.
    
    - **skip**: Number of records to skip
    - **limit**: Maximum number of records to return
    - **content_type**: Filter by content type
    """
    content_repo = ContentRepository(db)
    
    if content_type:
        contents = content_repo.get_by_type(content_type, skip=skip, limit=limit)
    else:
        contents = content_repo.get_all(skip=skip, limit=limit)
    
    return contents


@router.get("/user/{user_id}", response_model=List[ContentResponse])
async def get_user_content(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all content for a specific user"""
    # Verify user exists
    user_repo = UserRepository(db)
    if not user_repo.exists(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    content_repo = ContentRepository(db)
    
    try:
        contents = content_repo.get_user_content(user_id, skip=skip, limit=limit)
        return contents
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get user content: {str(e)}"
        )


@router.get("/search/by-tags")
async def search_by_tags(
    tags: List[str],
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Search content by tags.
    
    - **tags**: List of tags to search for
    - **skip**: Number of records to skip
    - **limit**: Maximum number of records to return
    """
    content_repo = ContentRepository(db)
    
    try:
        contents = content_repo.search_by_tags(tags, skip=skip, limit=limit)
        return contents
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )


@router.get("/search/text")
async def search_content(
    query: str,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Full-text search in content.
    
    - **query**: Search query string
    - **skip**: Number of records to skip
    - **limit**: Maximum number of records to return
    """
    content_repo = ContentRepository(db)
    
    try:
        contents = content_repo.search_content(query, skip=skip, limit=limit)
        return contents
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )


@router.get("/unprocessed/", response_model=List[ContentResponse])
async def get_unprocessed_content(
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get content that hasn't been processed yet.
    
    Useful for batch processing workflows.
    """
    content_repo = ContentRepository(db)
    
    try:
        contents = content_repo.get_unprocessed_content(limit=limit)
        return contents
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get unprocessed content: {str(e)}"
        )


@router.put("/{content_id}", response_model=ContentResponse)
async def update_content(
    content_id: int,
    content_data: ContentUpdate,
    db: Session = Depends(get_db)
):
    """Update content"""
    content_repo = ContentRepository(db)
    
    content = content_repo.get(content_id)
    if not content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Content not found"
        )
    
    try:
        updated_content = content_repo.update(content_id, content_data.dict(exclude_unset=True))
        return updated_content
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update content: {str(e)}"
        )


@router.put("/{content_id}/processing-status")
async def update_processing_status(
    content_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    """
    Update content processing status.
    
    - **content_id**: Content ID
    - **status**: New status (pending, processing, completed, failed)
    """
    content_repo = ContentRepository(db)
    
    content = content_repo.get(content_id)
    if not content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Content not found"
        )
    
    valid_statuses = ['pending', 'processing', 'completed', 'failed']
    if status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
        )
    
    try:
        updated_content = content_repo.update_processing_status(content_id, status)
        return {
            "content_id": content_id,
            "processing_status": updated_content.processing_status,
            "updated_at": updated_content.updated_at
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update status: {str(e)}"
        )


@router.delete("/{content_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_content(
    content_id: int,
    db: Session = Depends(get_db)
):
    """Delete content"""
    content_repo = ContentRepository(db)
    
    content = content_repo.get(content_id)
    if not content:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Content not found"
        )
    
    try:
        content_repo.delete(content_id)
        return None
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete content: {str(e)}"
        )


@router.get("/statistics/by-type")
async def get_content_statistics_by_type(
    db: Session = Depends(get_db)
):
    """
    Get content statistics grouped by type.
    
    Returns count of content items for each type.
    """
    content_repo = ContentRepository(db)
    
    try:
        from sqlalchemy import func
        from src.database.models import Content
        
        stats = db.query(
            Content.content_type,
            func.count(Content.id).label('count')
        ).group_by(Content.content_type).all()
        
        return {
            "statistics": [
                {"content_type": stat[0], "count": stat[1]}
                for stat in stats
            ],
            "total_content": sum(stat[1] for stat in stats)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get statistics: {str(e)}"
        )


@router.get("/statistics/processing")
async def get_processing_statistics(
    db: Session = Depends(get_db)
):
    """
    Get content processing statistics.
    
    Returns count of content items by processing status.
    """
    content_repo = ContentRepository(db)
    
    try:
        from sqlalchemy import func
        from src.database.models import Content
        
        stats = db.query(
            Content.processing_status,
            func.count(Content.id).label('count')
        ).group_by(Content.processing_status).all()
        
        return {
            "statistics": [
                {"status": stat[0], "count": stat[1]}
                for stat in stats
            ],
            "total_content": sum(stat[1] for stat in stats)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get statistics: {str(e)}"
        )
