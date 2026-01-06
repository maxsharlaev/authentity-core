"""
Controller for group management.
"""
from typing import List, Optional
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

    async def create_group(self, project_id: UUID, name: str, active: bool = True) -> UserGroup:
        """
        Create a new group.

        Args:
            project_id: Project ID
            name: Group name
            active: Group active status (default: True)

        Returns:
            Created group
        """
        group = await self.group_repo.create(
            project_id=project_id,
            name=name,
            active=active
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

    async def list_project_groups(
        self,
        project_id: UUID,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        active: Optional[bool] = None,
        sort_by: Optional[str] = None,
        order: str = "asc"
    ) -> List[UserGroup]:
        """
        Get list of groups in project with pagination, search and sorting.

        Args:
            project_id: Project ID
            skip: Number of records to skip
            limit: Maximum number of records
            search: Search string for name
            active: Filter by active status (optional)
            sort_by: Field to sort by (name, project, created_at, ID)
            order: Sort order (asc, desc)

        Returns:
            List of groups
        """
        from sqlalchemy import select, asc, desc
        from database.models import UserGroup

        query = select(UserGroup).filter(UserGroup.project_id == project_id)

        # Apply active filter
        if active is not None:
            query = query.filter(UserGroup.active == active)

        # Apply search
        if search:
            query = query.filter(UserGroup.name.ilike(f"%{search}%"))

        # Apply sorting
        if sort_by == "name":
            column = UserGroup.name
        elif sort_by == "created_at":
            column = UserGroup.created_at
        elif sort_by == "ID":
            column = UserGroup.ID
        else:
            column = UserGroup.created_at  # Default to created_at

        if order.lower() == "desc":
            query = query.order_by(desc(column))
        else:
            query = query.order_by(asc(column))

        # Apply pagination
        query = query.offset(skip).limit(limit)

        result = await self.session.execute(query)
        return list(result.scalars().all())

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

    async def update_group(self, group_id: UUID, name: Optional[str] = None, active: Optional[bool] = None) -> UserGroup:
        """
        Update group.

        Args:
            group_id: Group ID
            name: New group name (optional)
            active: Active status (optional)

        Returns:
            Updated group

        Raises:
            HTTPException: If group not found
        """
        update_data = {}
        if name is not None:
            update_data["name"] = name
        if active is not None:
            update_data["active"] = active
        
        if not update_data:
            return await self.get_group(group_id)
        
        updated_group = await self.group_repo.update(group_id, **update_data)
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

    async def list_group_users(
        self,
        group_id: UUID,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        sort_by: Optional[str] = None,
        order: str = "asc"
    ) -> List[dict]:
        """
        Get list of users in group with pagination, search and sorting.

        Args:
            group_id: Group ID
            skip: Number of records to skip
            limit: Maximum number of records
            search: Search string for user name
            sort_by: Field to sort by (name, ID)
            order: Sort order (asc, desc)

        Returns:
            List of user dictionaries
        """
        from database.models import UserToUserGroup, User
        from sqlalchemy import select, asc, desc

        query = select(User).join(
            UserToUserGroup, User.ID == UserToUserGroup.user_id
        ).filter(UserToUserGroup.group_id == group_id)

        # Apply search
        if search:
            query = query.filter(User.name.ilike(f"%{search}%"))

        # Apply sorting
        if sort_by == "name":
            column = User.name
        elif sort_by == "ID":
            column = User.ID
        else:
            column = User.ID  # Default

        if order.lower() == "desc":
            query = query.order_by(desc(column))
        else:
            query = query.order_by(asc(column))

        # Apply pagination
        query = query.offset(skip).limit(limit)

        result = await self.session.execute(query)
        users_list = result.scalars().all()

        return [
            {
                "ID": str(user.ID),
                "name": user.name
            }
            for user in users_list
        ]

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















