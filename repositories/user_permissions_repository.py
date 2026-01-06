"""
Repository for user permission operations.
"""
from typing import Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database.models import UserPermissions
from repositories.base import BaseRepository


class UserPermissionsRepository(BaseRepository[UserPermissions]):
    """Repository for user permission operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(UserPermissions, session)

    async def get_by_user_and_entity(
        self,
        user_id: UUID,
        entity_id: UUID,
        item_id: Optional[str] = None
    ) -> Optional[UserPermissions]:
        """
        Get user permissions for object.

        Args:
            user_id: User ID
            entity_id: External object ID
            item_id: Item ID (optional)

        Returns:
            User permissions or None
        """
        query = select(UserPermissions).filter(
            UserPermissions.user_id == user_id,
            UserPermissions.entity_id == entity_id
        )

        if item_id:
            query = query.filter(UserPermissions.item_id == item_id)
        else:
            query = query.filter(UserPermissions.item_id.is_(None))

        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: UUID) -> List[UserPermissions]:
        """
        Get all user permissions.

        Args:
            user_id: User ID

        Returns:
            List of permissions
        """
        return await self.filter(UserPermissions.user_id == user_id)

    async def get_by_user_and_project(
        self,
        user_id: UUID,
        project_id: UUID
    ) -> List[UserPermissions]:
        """
        Get user permissions for project.

        Args:
            user_id: User ID
            project_id: Project ID

        Returns:
            List of permissions
        """
        return await self.filter(
            UserPermissions.user_id == user_id,
            UserPermissions.project_id == project_id
        )

    async def get_by_project_id(self, project_id: UUID) -> List[UserPermissions]:
        """
        Get all user permissions for project.

        Args:
            project_id: Project ID

        Returns:
            List of permissions
        """
        return await self.filter(UserPermissions.project_id == project_id)
