"""
Repository for user-user group relationship operations.
"""
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import UserToUserGroup
from repositories.base import BaseRepository


class UserToUserGroupRepository(BaseRepository[UserToUserGroup]):
    """Repository for user-user group relationship operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(UserToUserGroup, session)

    async def get_by_user_and_group(self, user_id: UUID, group_id: UUID) -> Optional[UserToUserGroup]:
        """
        Get relationship by user and group.

        Args:
            user_id: User ID
            group_id: Group ID

        Returns:
            Relationship or None
        """
        return await self.first(
            UserToUserGroup.user_id == user_id,
            UserToUserGroup.group_id == group_id
        )

    async def exists(self, user_id: UUID, group_id: UUID) -> bool:
        """
        Check if relationship exists.

        Args:
            user_id: User ID
            group_id: Group ID

        Returns:
            True if relationship exists
        """
        user_to_group = await self.get_by_user_and_group(user_id, group_id)
        return user_to_group is not None
