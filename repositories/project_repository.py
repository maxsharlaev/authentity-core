"""
Repository for project operations.
"""
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import Project
from repositories.base import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    """Repository for project operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Project, session)

    async def get_by_secret(self, secret: UUID) -> Optional[Project]:
        """
        Get project by secret key.

        Args:
            secret: Project secret key

        Returns:
            Project or None
        """
        return await self.first(Project.secret == secret)

    async def exists_by_secret(self, secret: UUID) -> bool:
        """
        Check if project exists by secret key.

        Args:
            secret: Project secret key

        Returns:
            True if project exists
        """
        project = await self.get_by_secret(secret)
        return project is not None
