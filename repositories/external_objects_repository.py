"""
Repository for external object operations.
"""
from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import ExternalObjects
from repositories.base import BaseRepository


class ExternalObjectsRepository(BaseRepository[ExternalObjects]):
    """Repository for external object operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(ExternalObjects, session)

    async def get_by_project_id(self, project_id: UUID) -> List[ExternalObjects]:
        """
        Get all project external objects.

        Args:
            project_id: Project ID

        Returns:
            List of external objects
        """
        return await self.filter(ExternalObjects.project_id == project_id)

    async def get_by_project_and_id(self, project_id: UUID, entity_id: UUID) -> Optional[ExternalObjects]:
        """
        Get external object by ID and project.

        Args:
            project_id: Project ID
            entity_id: External object ID

        Returns:
            External object or None
        """
        return await self.first(
            ExternalObjects.ID == entity_id,
            ExternalObjects.project_id == project_id
        )
