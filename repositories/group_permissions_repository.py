"""
Repository for group permission operations.
"""
from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database.models import GroupPermissions, PermissionsType
from repositories.base import BaseRepository


class GroupPermissionsRepository(BaseRepository[GroupPermissions]):
    """Repository for group permission operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(GroupPermissions, session)

    async def get_by_group_and_entity(
        self,
        group_id: UUID,
        entity_id: UUID,
        item_id: Optional[str] = None
    ) -> Optional[GroupPermissions]:
        """
        Get group permissions for object.

        Args:
            group_id: Group ID
            entity_id: External object ID
            item_id: Item ID (optional)

        Returns:
            Group permissions or None
        """
        query = select(GroupPermissions).filter(
            GroupPermissions.group_id == group_id,
            GroupPermissions.entity_id == entity_id
        )

        if item_id:
            query = query.filter(GroupPermissions.item_id == item_id)
        else:
            query = query.filter(GroupPermissions.item_id.is_(None))

        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_group_id(self, group_id: UUID) -> List[GroupPermissions]:
        """
        Get all group permissions.

        Args:
            group_id: Group ID

        Returns:
            List of permissions
        """
        return await self.filter(GroupPermissions.group_id == group_id)
