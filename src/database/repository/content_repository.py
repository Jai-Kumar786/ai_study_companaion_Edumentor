"""
Content repository for content management operations
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_
import logging

from ..models import Content
from .base import BaseRepository

logger = logging.getLogger(__name__)


class ContentRepository(BaseRepository[Content]):
    """Repository for Content model"""
    
    def __init__(self, db: Session):
        super().__init__(Content, db)
    
    def create_content(self, user_id: int, content_data: dict) -> Content:
        """Create new content for a user"""
        try:
            content_data['user_id'] = user_id
            content = self.create(content_data)
            logger.info(f"Created content {content.id} for user {user_id}")
            return content
        except Exception as e:
            logger.error(f"Failed to create content: {e}")
            raise
    
    def get_user_content(
        self,
        user_id: int,
        content_type: Optional[str] = None,
        skip: int = 0,
        limit: int = 20
    ) -> List[Content]:
        """Get all content for a user"""
        try:
            query = self.db.query(Content).filter(Content.user_id == user_id)
            
            if content_type:
                query = query.filter(Content.content_type == content_type)
            
            return query.order_by(desc(Content.created_at))\
                .offset(skip)\
                .limit(limit)\
                .all()
        except Exception as e:
            logger.error(f"Failed to get content for user {user_id}: {e}")
            raise
    
    def search_by_tags(self, user_id: int, tags: List[str]) -> List[Content]:
        """Search content by tags"""
        try:
            from sqlalchemy import any_
            
            # Find content where any of the provided tags match
            results = []
            for tag in tags:
                content_items = self.db.query(Content)\
                    .filter(
                        Content.user_id == user_id,
                        Content.tags.any(tag)
                    )\
                    .all()
                results.extend(content_items)
            
            # Remove duplicates and sort
            unique_results = list({c.id: c for c in results}.values())
            return sorted(unique_results, key=lambda x: x.created_at, reverse=True)
        except Exception as e:
            logger.error(f"Failed to search content by tags: {e}")
            raise
    
    def search_content(self, user_id: int, query: str) -> List[Content]:
        """Search content by title or text"""
        try:
            search_pattern = f"%{query}%"
            return self.db.query(Content)\
                .filter(
                    Content.user_id == user_id,
                    or_(
                        Content.title.ilike(search_pattern),
                        Content.content_text.ilike(search_pattern)
                    )
                )\
                .order_by(desc(Content.created_at))\
                .all()
        except Exception as e:
            logger.error(f"Failed to search content: {e}")
            raise
    
    def mark_as_processed(self, content_id: int) -> Optional[Content]:
        """Mark content as processed"""
        return self.update(content_id, {
            'is_processed': True,
            'processing_status': 'completed'
        })
    
    def get_unprocessed_content(self, user_id: int) -> List[Content]:
        """Get all unprocessed content for a user"""
        try:
            return self.db.query(Content)\
                .filter(
                    Content.user_id == user_id,
                    Content.is_processed == False
                )\
                .order_by(Content.created_at)\
                .all()
        except Exception as e:
            logger.error(f"Failed to get unprocessed content: {e}")
            raise
