"""
Base repository class with generic CRUD operations
"""

from typing import Generic, TypeVar, Type, Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc
from datetime import datetime
import logging

# Type variable for model
ModelType = TypeVar("ModelType")

logger = logging.getLogger(__name__)


class BaseRepository(Generic[ModelType]):
    """
    Base repository class providing generic CRUD operations
    
    This class implements the Repository pattern to abstract database operations
    and provide a clean interface for data access.
    """
    
    def __init__(self, model: Type[ModelType], db: Session):
        """
        Initialize repository with model and database session
        
        Args:
            model: SQLAlchemy model class
            db: Database session
        """
        self.model = model
        self.db = db
    
    def create(self, obj_in: Dict[str, Any]) -> ModelType:
        """
        Create a new record
        
        Args:
            obj_in: Dictionary with object data
            
        Returns:
            Created model instance
            
        Raises:
            Exception: If creation fails
        """
        try:
            db_obj = self.model(**obj_in)
            self.db.add(db_obj)
            self.db.commit()
            self.db.refresh(db_obj)
            logger.info(f"Created {self.model.__name__} with ID: {db_obj.id}")
            return db_obj
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to create {self.model.__name__}: {e}")
            raise
    
    def get(self, id: int) -> Optional[ModelType]:
        """
        Get a record by ID
        
        Args:
            id: Record ID
            
        Returns:
            Model instance or None if not found
        """
        try:
            return self.db.query(self.model).filter(self.model.id == id).first()
        except Exception as e:
            logger.error(f"Failed to get {self.model.__name__} with ID {id}: {e}")
            raise
    
    def get_multi(
        self,
        skip: int = 0,
        limit: int = 100,
        order_by: Optional[str] = None,
        order_desc: bool = False
    ) -> List[ModelType]:
        """
        Get multiple records with pagination and sorting
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            order_by: Column name to order by
            order_desc: If True, order descending
            
        Returns:
            List of model instances
        """
        try:
            query = self.db.query(self.model)
            
            # Apply ordering
            if order_by and hasattr(self.model, order_by):
                order_column = getattr(self.model, order_by)
                if order_desc:
                    query = query.order_by(desc(order_column))
                else:
                    query = query.order_by(asc(order_column))
            
            return query.offset(skip).limit(limit).all()
        except Exception as e:
            logger.error(f"Failed to get multiple {self.model.__name__}: {e}")
            raise
    
    def update(self, id: int, obj_in: Dict[str, Any]) -> Optional[ModelType]:
        """
        Update a record
        
        Args:
            id: Record ID
            obj_in: Dictionary with updated data
            
        Returns:
            Updated model instance or None if not found
            
        Raises:
            Exception: If update fails
        """
        try:
            db_obj = self.get(id)
            if not db_obj:
                logger.warning(f"{self.model.__name__} with ID {id} not found")
                return None
            
            # Update fields
            for field, value in obj_in.items():
                if hasattr(db_obj, field):
                    setattr(db_obj, field, value)
            
            # Update timestamp if exists
            if hasattr(db_obj, 'updated_at'):
                db_obj.updated_at = datetime.now()
            
            self.db.commit()
            self.db.refresh(db_obj)
            logger.info(f"Updated {self.model.__name__} with ID: {id}")
            return db_obj
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update {self.model.__name__} with ID {id}: {e}")
            raise
    
    def delete(self, id: int) -> bool:
        """
        Delete a record (hard delete)
        
        Args:
            id: Record ID
            
        Returns:
            True if deleted, False if not found
            
        Raises:
            Exception: If deletion fails
        """
        try:
            db_obj = self.get(id)
            if not db_obj:
                logger.warning(f"{self.model.__name__} with ID {id} not found")
                return False
            
            self.db.delete(db_obj)
            self.db.commit()
            logger.info(f"Deleted {self.model.__name__} with ID: {id}")
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to delete {self.model.__name__} with ID {id}: {e}")
            raise
    
    def soft_delete(self, id: int) -> Optional[ModelType]:
        """
        Soft delete a record (mark as inactive)
        
        Args:
            id: Record ID
            
        Returns:
            Updated model instance or None if not found
        """
        if not hasattr(self.model, 'is_active'):
            raise NotImplementedError(f"{self.model.__name__} does not support soft delete")
        
        return self.update(id, {'is_active': False})
    
    def count(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """
        Count records with optional filters
        
        Args:
            filters: Dictionary of field:value pairs to filter by
            
        Returns:
            Number of records
        """
        try:
            query = self.db.query(func.count(self.model.id))
            
            if filters:
                for field, value in filters.items():
                    if hasattr(self.model, field):
                        query = query.filter(getattr(self.model, field) == value)
            
            return query.scalar()
        except Exception as e:
            logger.error(f"Failed to count {self.model.__name__}: {e}")
            raise
    
    def exists(self, id: int) -> bool:
        """
        Check if a record exists
        
        Args:
            id: Record ID
            
        Returns:
            True if exists, False otherwise
        """
        try:
            return self.db.query(
                self.db.query(self.model).filter(self.model.id == id).exists()
            ).scalar()
        except Exception as e:
            logger.error(f"Failed to check existence of {self.model.__name__} with ID {id}: {e}")
            raise
    
    def filter_by(self, **kwargs) -> List[ModelType]:
        """
        Filter records by field values
        
        Args:
            **kwargs: Field name and value pairs
            
        Returns:
            List of matching model instances
        """
        try:
            query = self.db.query(self.model)
            
            for field, value in kwargs.items():
                if hasattr(self.model, field):
                    query = query.filter(getattr(self.model, field) == value)
            
            return query.all()
        except Exception as e:
            logger.error(f"Failed to filter {self.model.__name__}: {e}")
            raise
    
    def bulk_create(self, objects: List[Dict[str, Any]]) -> List[ModelType]:
        """
        Create multiple records in bulk
        
        Args:
            objects: List of dictionaries with object data
            
        Returns:
            List of created model instances
            
        Raises:
            Exception: If bulk creation fails
        """
        try:
            db_objects = [self.model(**obj) for obj in objects]
            self.db.bulk_save_objects(db_objects, return_defaults=True)
            self.db.commit()
            logger.info(f"Bulk created {len(db_objects)} {self.model.__name__} records")
            return db_objects
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to bulk create {self.model.__name__}: {e}")
            raise
    
    def bulk_update(self, updates: List[Dict[str, Any]]) -> int:
        """
        Update multiple records in bulk
        
        Args:
            updates: List of dictionaries with 'id' and update data
            
        Returns:
            Number of records updated
            
        Raises:
            Exception: If bulk update fails
        """
        try:
            count = 0
            for update_data in updates:
                if 'id' not in update_data:
                    continue
                
                record_id = update_data.pop('id')
                if self.update(record_id, update_data):
                    count += 1
            
            logger.info(f"Bulk updated {count} {self.model.__name__} records")
            return count
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to bulk update {self.model.__name__}: {e}")
            raise
    
    def get_or_create(
        self,
        defaults: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> tuple[ModelType, bool]:
        """
        Get an existing record or create a new one
        
        Args:
            defaults: Default values for creation
            **kwargs: Filter criteria
            
        Returns:
            Tuple of (model instance, created flag)
        """
        try:
            # Try to get existing record
            query = self.db.query(self.model)
            for field, value in kwargs.items():
                if hasattr(self.model, field):
                    query = query.filter(getattr(self.model, field) == value)
            
            instance = query.first()
            
            if instance:
                return instance, False
            
            # Create new record
            create_data = {**kwargs, **(defaults or {})}
            instance = self.create(create_data)
            return instance, True
            
        except Exception as e:
            logger.error(f"Failed to get_or_create {self.model.__name__}: {e}")
            raise
    
    def refresh(self, obj: ModelType) -> ModelType:
        """
        Refresh an object from the database
        
        Args:
            obj: Model instance to refresh
            
        Returns:
            Refreshed model instance
        """
        self.db.refresh(obj)
        return obj
    
    def commit(self):
        """Commit the current transaction"""
        try:
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to commit transaction: {e}")
            raise
    
    def rollback(self):
        """Rollback the current transaction"""
        self.db.rollback()
