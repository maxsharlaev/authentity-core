"""
Controller for user management.
"""
from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from database.models import User, Project
from repositories.user_repository import UserRepository
from repositories.user_to_project_repository import UserToProjectRepository
from controllers.base_controller import BaseController
from auth.password_service import get_password_hash


class UserController(BaseController[User]):
    """Controller for user operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(session)
        self.user_repo = UserRepository(session)
        self.user_to_project_repo = UserToProjectRepository(session)

    async def create_zero_user(self, name: str, password: str) -> User:
        """
        Create zero user (system administrator) with project_id = NULL.

        Args:
            name: User name
            password: User password (plain text)

        Returns:
            Created user

        Raises:
            HTTPException: If user with this name already exists
        """
        if await self.user_repo.exists_by_name(name):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this name already exists"
            )

        hashed_password = get_password_hash(password)
        user = await self.user_repo.create(
            name=name,
            password=hashed_password,
            project_id=None,
            active=True
        )
        return user

    async def create_project_user(self, name: str, password: str, project_id: UUID) -> User:
        """
        Create project user with project_id = project_id.

        Args:
            name: User name
            password: User password (plain text)
            project_id: Project ID

        Returns:
            Created user

        Raises:
            HTTPException: If user with this name already exists
        """
        if await self.user_repo.exists_by_name(name):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this name already exists"
            )

        hashed_password = get_password_hash(password)
        user = await self.user_repo.create(
            name=name,
            password=hashed_password,
            project_id=project_id,
            active=True
        )

        # Automatically add user to project
        await self.user_to_project_repo.get_or_create(user.ID, project_id)

        return user

    async def get_user(self, user_id: UUID) -> Optional[User]:
        """
        Get user by ID.

        Args:
            user_id: User ID

        Returns:
            User or None
        """
        return await self.user_repo.get_by_id(user_id)

    async def get_user_by_name(self, name: str) -> Optional[User]:
        """
        Get user by name.

        Args:
            name: User name

        Returns:
            User or None
        """
        return await self.user_repo.get_by_name(name)

    async def list_users(
        self,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        project_id: Optional[UUID] = None,
        filter_zero_users: bool = False,
        active: Optional[bool] = None,
        sort_by: Optional[str] = None,
        order: str = "asc"
    ) -> List[User]:
        """
        Get list of all users with pagination, search, filter and sorting.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records
            search: Search string for name
            project_id: Filter by project_id (UUID for project users)
            filter_zero_users: If True, filter for zero users (project_id IS NULL)
            active: Filter by active status (True = active, False = inactive)
            sort_by: Field to sort by (name, ID)
            order: Sort order (asc, desc)

        Returns:
            List of users
        """
        from sqlalchemy import select, asc, desc
        from database.models import User
        
        query = select(User)
        
        # Apply project_id filter
        if filter_zero_users:
            # Explicitly filter for zero users (project_id IS NULL)
            query = query.filter(User.project_id.is_(None))
        elif project_id is not None:
            # Filter by specific project_id
            query = query.filter(User.project_id == project_id)
        
        # Apply active filter
        if active is not None:
            query = query.filter(User.active == active)
        
        # Apply search
        if search:
            query = query.filter(User.name.ilike(f"%{search}%"))
        
        # Apply sorting
        if sort_by == "name":
            column = User.name
        elif sort_by == "project":
            column = User.project_id  # Sort by project_id
        elif sort_by == "created_at":
            column = User.created_at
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
        return list(result.scalars().all())

    async def list_project_users(
        self,
        project_id: UUID,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        sort_by: Optional[str] = None,
        order: str = "asc"
    ) -> List[User]:
        """
        Get list of users in project with pagination, search and sorting.

        Args:
            project_id: Project ID
            skip: Number of records to skip
            limit: Maximum number of records
            search: Search string for name
            sort_by: Field to sort by (name, ID)
            order: Sort order (asc, desc)

        Returns:
            List of users
        """
        from database.models import UserToProject
        from sqlalchemy import select, asc, desc

        query = select(User).join(
            UserToProject, User.ID == UserToProject.user_id
        ).filter(UserToProject.project_id == project_id)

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
        return list(result.scalars().all())

    async def update_user(self, user_id: UUID, name: Optional[str] = None, password: Optional[str] = None, active: Optional[bool] = None, data: Optional[dict] = None) -> Optional[User]:
        """
        Update user.

        Args:
            user_id: User ID
            name: New user name (optional)
            password: New user password (optional, plain text)
            active: Active status (optional)
            data: Metadata JSON (optional)

        Returns:
            Updated user or None if not found

        Raises:
            HTTPException: If user with this name already exists
        """
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            return None

        # Check if new name conflicts with existing user
        if name and name != user.name:
            existing_user = await self.user_repo.get_by_name(name)
            if existing_user and existing_user.ID != user_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="User with this name already exists"
                )

        update_data = {}
        if name is not None:
            update_data["name"] = name
        if password is not None:
            update_data["password"] = get_password_hash(password)
        if active is not None:
            update_data["active"] = active
        if data is not None:
            update_data["data"] = data

        if not update_data:
            return user

        return await self.user_repo.update(user_id, **update_data)

    async def delete_user(self, user_id: UUID) -> bool:
        """
        Delete user.

        Args:
            user_id: User ID

        Returns:
            True if deleted, False if not found
        """
        return await self.user_repo.delete(user_id)

    async def assign_user_to_project(self, user_id: UUID, project_id: UUID) -> bool:
        """
        Add user to project (create UserToProject relationship).

        Args:
            user_id: User ID
            project_id: Project ID

        Returns:
            True if assigned, False if already assigned

        Raises:
            HTTPException: If user or project not found
        """
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Check if relationship already exists
        existing = await self.user_to_project_repo.get_by_user_and_project(user_id, project_id)
        if existing:
            return False

        # Create relationship
        await self.user_to_project_repo.create(
            user_id=user_id,
            project_id=project_id
        )
        return True

    async def unassign_user_from_project(self, user_id: UUID, project_id: UUID) -> bool:
        """
        Remove user from project (delete UserToProject relationship).

        Args:
            user_id: User ID
            project_id: Project ID

        Returns:
            True if unassigned, False if not found
        """
        user_to_project = await self.user_to_project_repo.get_by_user_and_project(user_id, project_id)
        if not user_to_project:
            return False

        await self.user_to_project_repo.delete(user_to_project.ID)
        return True















