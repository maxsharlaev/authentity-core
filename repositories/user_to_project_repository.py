"""
Repository for user-project relationship operations.
"""
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import UserToProject
from repositories.base import BaseRepository


class UserToProjectRepository(BaseRepository[UserToProject]):
    """Repository for user-project relationship operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(UserToProject, session)

    async def get_by_user_and_project(self, user_id: UUID, project_id: UUID) -> Optional[UserToProject]:
        """
        Get relationship by user and project.

        Args:
            user_id: User ID
            project_id: Project ID

        Returns:
            Relationship or None
        """
        return await self.first(
            UserToProject.user_id == user_id,
            UserToProject.project_id == project_id
        )

    async def get_or_create(self, user_id: UUID, project_id: UUID) -> UserToProject:
        """
        Get existing relationship or create new one.

        Args:
            user_id: User ID
            project_id: Project ID

        Returns:
            user_to_project relationship
        """
        user_to_project = await self.get_by_user_and_project(user_id, project_id)
        if not user_to_project:
            user_to_project = await self.create(
                user_id=user_id,
                project_id=project_id
            )
        return user_to_project

    async def exists(self, user_id: UUID, project_id: UUID) -> bool:
        """
        Check if relationship exists.

        Args:
            user_id: User ID
            project_id: Project ID

        Returns:
            True if relationship exists
        """
        user_to_project = await self.get_by_user_and_project(user_id, project_id)
        return user_to_project is not None
