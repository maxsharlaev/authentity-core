"""
Repository for user group operations.
"""
from typing import List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from database.models import UserGroup, UserToUserGroup
from repositories.base import BaseRepository


class UserGroupRepository(BaseRepository[UserGroup]):
    """Repository for user group operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(UserGroup, session)

    async def get_by_project_id(self, project_id: UUID) -> List[UserGroup]:
        """
        Get all project groups.

        Args:
            project_id: Project ID

        Returns:
            List of groups
        """
        return await self.filter(UserGroup.project_id == project_id)

    async def get_user_groups(self, user_id: UUID, project_id: UUID) -> List[UserGroup]:
        """
        Get all user groups in project (only active groups).

        Args:
            user_id: User ID
            project_id: Project ID

        Returns:
            List of groups
        """
        result = await self.session.execute(
            select(UserGroup)
            .join(UserToUserGroup)
            .filter(
                UserToUserGroup.user_id == user_id,
                UserGroup.project_id == project_id,
                UserGroup.active == True  # Only active groups
            )
        )
        return list(result.scalars().all())
