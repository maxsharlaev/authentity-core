"""
Base controller with common functionality.
"""
from typing import Generic, TypeVar, Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

ModelType = TypeVar("ModelType")


class BaseController(Generic[ModelType]):
    """
    Base controller with common CRUD operations.
    """
    def __init__(self, session: AsyncSession):
        """
        Args:
            session: Database session
        """
        self.session = session















