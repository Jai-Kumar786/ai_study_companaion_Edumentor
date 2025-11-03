"""
User repository for user-specific database operations
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, and_
from datetime import datetime
import logging

from ..models import User, UserAnalytics
from ..schemas import UserCreate, UserUpdate
from .base import BaseRepository

logger = logging.getLogger(__name__)


class UserRepository(BaseRepository[User]):
    """Repository for User model with specific operations"""
    
    def __init__(self, db: Session):
        super().__init__(User, db)
    
    def create_user(self, user_data: UserCreate) -> User:
        """
        Create a new user with hashed password
        
        Args:
            user_data: User creation data
            
        Returns:
            Created user instance
        """
        try:
            # In production, use proper password hashing (bcrypt, argon2, etc.)
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            
            user_dict = user_data.model_dump()
            password = user_dict.pop('password', None)
            
            if password:
                user_dict['hashed_password'] = pwd_context.hash(password)
            
            user = self.create(user_dict)
            
            # Create associated analytics record
            analytics = UserAnalytics(user_id=user.id)
            self.db.add(analytics)
            self.db.commit()
            
            logger.info(f"Created user: {user.username} with analytics")
            return user
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to create user: {e}")
            raise
    
    def get_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email address
        
        Args:
            email: User email
            
        Returns:
            User instance or None
        """
        try:
            return self.db.query(User).filter(User.email == email).first()
        except Exception as e:
            logger.error(f"Failed to get user by email {email}: {e}")
            raise
    
    def get_by_username(self, username: str) -> Optional[User]:
        """
        Get user by username
        
        Args:
            username: Username
            
        Returns:
            User instance or None
        """
        try:
            return self.db.query(User).filter(User.username == username).first()
        except Exception as e:
            logger.error(f"Failed to get user by username {username}: {e}")
            raise
    
    def get_with_analytics(self, user_id: int) -> Optional[User]:
        """
        Get user with analytics data eagerly loaded
        
        Args:
            user_id: User ID
            
        Returns:
            User instance with analytics or None
        """
        try:
            return self.db.query(User)\
                .options(joinedload(User.analytics))\
                .filter(User.id == user_id)\
                .first()
        except Exception as e:
            logger.error(f"Failed to get user with analytics for ID {user_id}: {e}")
            raise
    
    def get_with_sessions(self, user_id: int, limit: int = 10) -> Optional[User]:
        """
        Get user with recent study sessions
        
        Args:
            user_id: User ID
            limit: Number of recent sessions to load
            
        Returns:
            User instance with sessions or None
        """
        try:
            user = self.db.query(User)\
                .options(joinedload(User.sessions))\
                .filter(User.id == user_id)\
                .first()
            
            if user and user.sessions:
                # Sort sessions by created_at descending and limit
                user.sessions = sorted(
                    user.sessions,
                    key=lambda x: x.created_at,
                    reverse=True
                )[:limit]
            
            return user
        except Exception as e:
            logger.error(f"Failed to get user with sessions for ID {user_id}: {e}")
            raise
    
    def update_preferences(self, user_id: int, preferences: Dict[str, Any]) -> Optional[User]:
        """
        Update user preferences
        
        Args:
            user_id: User ID
            preferences: Dictionary of preferences
            
        Returns:
            Updated user instance or None
        """
        try:
            user = self.get(user_id)
            if not user:
                return None
            
            # Merge with existing preferences
            current_prefs = user.preferences or {}
            updated_prefs = {**current_prefs, **preferences}
            
            return self.update(user_id, {'preferences': updated_prefs})
        except Exception as e:
            logger.error(f"Failed to update preferences for user {user_id}: {e}")
            raise
    
    def update_last_login(self, user_id: int) -> Optional[User]:
        """
        Update user's last login timestamp
        
        Args:
            user_id: User ID
            
        Returns:
            Updated user instance or None
        """
        return self.update(user_id, {'last_login': datetime.now()})
    
    def authenticate(self, username: str, password: str) -> Optional[User]:
        """
        Authenticate user with username and password
        
        Args:
            username: Username or email
            password: Plain text password
            
        Returns:
            User instance if authenticated, None otherwise
        """
        try:
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            
            # Try to find user by username or email
            user = self.db.query(User).filter(
                or_(User.username == username, User.email == username)
            ).first()
            
            if not user:
                return None
            
            # Verify password
            if not pwd_context.verify(password, user.hashed_password):
                return None
            
            # Update last login
            self.update_last_login(user.id)
            
            return user
            
        except Exception as e:
            logger.error(f"Authentication failed for {username}: {e}")
            return None
    
    def search_users(
        self,
        query: str,
        skip: int = 0,
        limit: int = 20
    ) -> List[User]:
        """
        Search users by username, email, or full name
        
        Args:
            query: Search query
            skip: Number of records to skip
            limit: Maximum number of records
            
        Returns:
            List of matching users
        """
        try:
            search_pattern = f"%{query}%"
            return self.db.query(User).filter(
                or_(
                    User.username.ilike(search_pattern),
                    User.email.ilike(search_pattern),
                    User.full_name.ilike(search_pattern)
                )
            ).offset(skip).limit(limit).all()
        except Exception as e:
            logger.error(f"Failed to search users with query '{query}': {e}")
            raise
    
    def get_active_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """
        Get all active users
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records
            
        Returns:
            List of active users
        """
        try:
            return self.db.query(User)\
                .filter(User.is_active == True)\
                .offset(skip)\
                .limit(limit)\
                .all()
        except Exception as e:
            logger.error(f"Failed to get active users: {e}")
            raise
    
    def get_superusers(self) -> List[User]:
        """
        Get all superusers
        
        Returns:
            List of superusers
        """
        try:
            return self.db.query(User)\
                .filter(User.is_superuser == True)\
                .all()
        except Exception as e:
            logger.error(f"Failed to get superusers: {e}")
            raise
    
    def deactivate_user(self, user_id: int) -> Optional[User]:
        """
        Deactivate a user account
        
        Args:
            user_id: User ID
            
        Returns:
            Updated user instance or None
        """
        return self.soft_delete(user_id)
    
    def activate_user(self, user_id: int) -> Optional[User]:
        """
        Activate a user account
        
        Args:
            user_id: User ID
            
        Returns:
            Updated user instance or None
        """
        return self.update(user_id, {'is_active': True})
    
    def change_password(self, user_id: int, new_password: str) -> Optional[User]:
        """
        Change user password
        
        Args:
            user_id: User ID
            new_password: New plain text password
            
        Returns:
            Updated user instance or None
        """
        try:
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            
            hashed_password = pwd_context.hash(new_password)
            return self.update(user_id, {'hashed_password': hashed_password})
        except Exception as e:
            logger.error(f"Failed to change password for user {user_id}: {e}")
            raise
    
    def get_user_stats(self, user_id: int) -> Dict[str, Any]:
        """
        Get user statistics
        
        Args:
            user_id: User ID
            
        Returns:
            Dictionary with user statistics
        """
        try:
            user = self.get_with_analytics(user_id)
            if not user:
                return {}
            
            # Count related records
            sessions_count = len(user.sessions) if user.sessions else 0
            content_count = len(user.content) if user.content else 0
            interactions_count = len(user.interactions) if user.interactions else 0
            
            stats = {
                'user_id': user.id,
                'username': user.username,
                'email': user.email,
                'is_active': user.is_active,
                'created_at': user.created_at,
                'last_login': user.last_login,
                'sessions_count': sessions_count,
                'content_count': content_count,
                'interactions_count': interactions_count,
            }
            
            # Add analytics if available
            if user.analytics:
                stats.update({
                    'total_sessions': user.analytics.total_sessions,
                    'total_study_hours': user.analytics.total_study_hours,
                    'average_accuracy': user.analytics.average_accuracy,
                    'learning_velocity': user.analytics.learning_velocity,
                    'consistency_score': user.analytics.consistency_score,
                })
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get stats for user {user_id}: {e}")
            raise
