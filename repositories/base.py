"""
Base repository with common CRUD operations.
"""
from typing import Generic, TypeVar, Optional, List, Type, Any
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.orm import selectinload
from database.models import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """
    Base repository with common CRUD operations.
    """
    def __init__(self, model: Type[ModelType], session: AsyncSession):
        """
        Args:
            model: SQLAlchemy model
            session: Async database session
        """
        self.model = model
        self.session = session

    async def get_by_id(self, id: UUID) -> Optional[ModelType]:
        """
        Get object by ID.

        Args:
            id: Object UUID

        Returns:
            Model object or None
        """
        result = await self.session.execute(
            select(self.model).filter(self.model.ID == id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        """
        Get all objects with pagination.

        Args:
            skip: Number of skipped records
            limit: Maximum number of records

        Returns:
            List of objects
        """
        result = await self.session.execute(
            select(self.model).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, **kwargs) -> ModelType:
        """
        Create new object.

        Args:
            **kwargs: Object fields

        Returns:
            Created object
        """
        obj = self.model(**kwargs)
        self.session.add(obj)
        await self.session.commit()
        await self.session.refresh(obj)
        return obj

    async def update(self, id: UUID, **kwargs) -> Optional[ModelType]:
        """
        Update object by ID.

        Args:
            id: Object UUID
            **kwargs: Fields to update

        Returns:
            Updated object or None
        """
        obj = await self.get_by_id(id)
        if not obj:
            return None

        for key, value in kwargs.items():
            setattr(obj, key, value)

        await self.session.commit()
        await self.session.refresh(obj)
        return obj

    async def delete(self, id: UUID) -> bool:
        """
        Delete object by ID.

        Args:
            id: Object UUID

        Returns:
            True if object was deleted, False if not found
        """
        obj = await self.get_by_id(id)
        if not obj:
            return False

        self.session.delete(obj)
        await self.session.commit()
        return True

    async def filter_by(self, **kwargs) -> List[ModelType]:
        """
        Filter objects by criteria.

        Args:
            **kwargs: Filter criteria

        Returns:
            List of objects
        """
        result = await self.session.execute(
            select(self.model).filter_by(**kwargs)
        )
        return list(result.scalars().all())

    async def filter(self, *conditions) -> List[ModelType]:
        """
        Filter objects by SQLAlchemy conditions.

        Args:
            *conditions: Filter conditions

        Returns:
            List of objects
        """
        result = await self.session.execute(
            select(self.model).filter(*conditions)
        )
        return list(result.scalars().all())

    async def first(self, *conditions) -> Optional[ModelType]:
        """
        Get first object by conditions.

        Args:
            *conditions: Filter conditions

        Returns:
            First object or None
        """
        result = await self.session.execute(
            select(self.model).filter(*conditions)
        )
        return result.scalar_one_or_none()
