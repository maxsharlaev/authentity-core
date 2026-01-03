"""
Controller for group management.
"""
from typing import List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from database.models import UserGroup
from repositories.user_group_repository import UserGroupRepository
from repositories.user_to_user_group_repository import UserToUserGroupRepository
from controllers.base_controller import BaseController


class GroupController(BaseController[UserGroup]):
    """Controller for group operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(session)
        self.group_repo = UserGroupRepository(session)
        self.user_to_group_repo = UserToUserGroupRepository(session)

    async def create_group(self, project_id: UUID, name: str) -> UserGroup:
        """
        Create a new group.

        Args:
            project_id: Project ID
            name: Group name

        Returns:
            Created group
        """
        group = await self.group_repo.create(
            project_id=project_id,
            name=name
        )
        return group

    async def get_group(self, group_id: UUID) -> UserGroup:
        """
        Get group by ID.

        Args:
            group_id: Group ID

        Returns:
            Group

        Raises:
            HTTPException: If group not found
        """
        group = await self.group_repo.get_by_id(group_id)
        if not group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found"
            )
        return group

    async def list_project_groups(self, project_id: UUID) -> List[UserGroup]:
        """
        Get list of groups in project.

        Args:
            project_id: Project ID

        Returns:
            List of groups
        """
        return await self.group_repo.get_by_project_id(project_id)

    async def get_user_groups(self, user_id: UUID, project_id: UUID) -> List[UserGroup]:
        """
        Get list of groups user belongs to in project.

        Args:
            user_id: User ID
            project_id: Project ID

        Returns:
            List of groups
        """
        return await self.group_repo.get_user_groups(user_id, project_id)

    async def update_group(self, group_id: UUID, name: str) -> UserGroup:
        """
        Update group.

        Args:
            group_id: Group ID
            name: New group name

        Returns:
            Updated group

        Raises:
            HTTPException: If group not found
        """
        updated_group = await self.group_repo.update(group_id, name=name)
        if not updated_group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found"
            )
        return updated_group

    async def delete_group(self, group_id: UUID) -> bool:
        """
        Delete group.

        Args:
            group_id: Group ID

        Returns:
            True if deleted, False if not found
        """
        return await self.group_repo.delete(group_id)

    async def add_user_to_group(self, user_id: UUID, group_id: UUID) -> bool:
        """
        Add user to group.

        Args:
            user_id: User ID
            group_id: Group ID

        Returns:
            True if added, False if already in group

        Raises:
            HTTPException: If user already in group
        """
        existing = await self.user_to_group_repo.get_by_user_and_group(user_id, group_id)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User already in group"
            )

        await self.user_to_group_repo.create(
            user_id=user_id,
            group_id=group_id
        )
        return True

    async def remove_user_from_group(self, user_id: UUID, group_id: UUID) -> bool:
        """
        Remove user from group.

        Args:
            user_id: User ID
            group_id: Group ID

        Returns:
            True if removed, False if not found
        """
        user_to_group = await self.user_to_group_repo.get_by_user_and_group(user_id, group_id)
        if not user_to_group:
            return False

        await self.user_to_group_repo.delete(user_to_group.ID)
        return True

    async def list_group_users(self, group_id: UUID) -> List[dict]:
        """
        Get list of users in group.

        Args:
            group_id: Group ID

        Returns:
            List of user dictionaries
        """
        from repositories.user_repository import UserRepository
        from database.models import UserToUserGroup

        user_repo = UserRepository(self.session)
        user_to_groups = await self.user_to_group_repo.filter(UserToUserGroup.group_id == group_id)

        users = []
        for user_to_group in user_to_groups:
            user = await user_repo.get_by_id(user_to_group.user_id)
            if user:
                users.append({
                    "ID": str(user.ID),
                    "name": user.name
                })

        return users

    async def verify_group_access(self, group_id: UUID, project_id: UUID) -> UserGroup:
        """
        Verify that group belongs to project.

        Args:
            group_id: Group ID
            project_id: Project ID

        Returns:
            Group object

        Raises:
            HTTPException: If group not found or doesn't belong to project
        """
        group = await self.group_repo.get_by_id(group_id)
        if not group or group.project_id != project_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found"
            )
        return group















