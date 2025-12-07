from typing import Generic, TypeVar, Type, Optional, List, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from utils.logger import setup_logger

T = TypeVar("T")

logger = setup_logger("database_core")

class BaseRepository(Generic[T]):
    def __init__(self, db: Session, model: Type[T]):
        self.db = db
        self.model = model

    def get_by_id(self, id: Any) -> Optional[T]:
        """Fetch a single record by its ID."""
        return self.db.get(self.model, id)

    def get_all(self) -> List[T]:
        """Fetch all records."""
        return self.db.query(self.model).all()

    def add(self, item: T, commit: bool = True) -> T:
        """Add a new record."""
        try:
            self.db.add(item)
            if commit:
                self.db.commit()
                self.db.refresh(item)
            return item
        except SQLAlchemyError as e:
            logger.error(f"Error adding {self.model.__name__}: {e}")
            self.db.rollback()
            raise e

    def update(self, id: Any, **kwargs) -> Optional[T]:
        """Update a record by ID."""
        try:
            item = self.get_by_id(id)
            if item:
                for key, value in kwargs.items():
                    setattr(item, key, value)
                self.db.commit()
                self.db.refresh(item)
            return item
        except SQLAlchemyError as e:
            logger.error(f"Error updating {self.model.__name__} {id}: {e}")
            self.db.rollback()
            raise e

    def delete(self, id: Any, commit: bool = True) -> bool:
        """Delete a record by ID."""
        try:
            item = self.get_by_id(id)
            if item:
                self.db.delete(item)
                if commit:
                    self.db.commit()
                return True
            return False
        except SQLAlchemyError as e:
            logger.error(f"Error deleting {self.model.__name__} {id}: {e}")
            self.db.rollback()
            return False
