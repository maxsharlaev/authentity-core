"""
Repository for user operations.
"""
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database.models import User
from repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for user operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(User, session)

    async def get_by_name(self, name: str) -> Optional[User]:
        """
        Get user by name.

        Args:
            name: User name

        Returns:
            User or None
        """
        return await self.first(User.name == name)

    async def exists_by_name(self, name: str) -> bool:
        """
        Check if user exists by name.

        Args:
            name: User name

        Returns:
            True if user exists
        """
        user = await self.get_by_name(name)
        return user is not None
