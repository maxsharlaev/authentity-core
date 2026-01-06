"""
Controller for project management.
"""
from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from database.models import Project
from repositories.project_repository import ProjectRepository
from controllers.base_controller import BaseController
import uuid


class ProjectController(BaseController[Project]):
    """Controller for project operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(session)
        self.repository = ProjectRepository(session)

    async def create_project(self, title: str, owner_id: Optional[UUID] = None, active: bool = True) -> Project:
        """
        Create a new project.

        Args:
            title: Project title
            owner_id: Owner user ID (None means created by system)
            active: Project active status (default: True)

        Returns:
            Created project
        """
        project = await self.repository.create(
            title=title,
            secret=uuid.uuid4(),
            owner_id=owner_id,
            active=active
        )
        return project

    async def get_project(self, project_id: UUID) -> Optional[Project]:
        """
        Get project by ID.

        Args:
            project_id: Project ID

        Returns:
            Project or None
        """
        return await self.repository.get_by_id(project_id)

    async def get_project_by_secret(self, secret: UUID) -> Optional[Project]:
        """
        Get project by secret key.

        Args:
            secret: Project secret key

        Returns:
            Project or None
        """
        return await self.repository.get_by_secret(secret)

    async def list_projects(
        self,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        owner_id: Optional[UUID] = None,
        filter_system_projects: bool = False,
        sort_by: Optional[str] = None,
        order: str = "asc"
    ) -> List[Project]:
        """
        Get list of all projects with pagination, search and sorting.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records
            search: Search string for title
            owner_id: Filter by owner_id (optional)
            filter_system_projects: Filter for system projects (owner_id is None)
            sort_by: Field to sort by (title, ID)
            order: Sort order (asc, desc)

        Returns:
            List of projects
        """
        from sqlalchemy import select
        from database.models import Project
        
        query = select(Project)
        
        # Apply owner_id filter
        if filter_system_projects:
            query = query.filter(Project.owner_id.is_(None))
        elif owner_id is not None:
            query = query.filter(Project.owner_id == owner_id)
        
        # Apply search filter
        if search:
            query = query.filter(Project.title.ilike(f"%{search}%"))
        
        # Apply sorting
        from sqlalchemy import asc, desc
        if sort_by == "title":
            column = Project.title
        elif sort_by == "owner":
            column = Project.owner_id  # Sort by owner_id
        elif sort_by == "created_at":
            column = Project.created_at
        elif sort_by == "ID":
            column = Project.ID
        else:
            column = Project.ID  # Default
        
        if order.lower() == "desc":
            query = query.order_by(desc(column))
        else:
            query = query.order_by(asc(column))
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update_project(self, project_id: UUID, title: Optional[str] = None, active: Optional[bool] = None) -> Optional[Project]:
        """
        Update project.

        Args:
            project_id: Project ID
            title: New project title (optional)
            active: New project active status (optional)

        Returns:
            Updated project or None if not found
        """
        update_data = {}
        if title is not None:
            update_data["title"] = title
        if active is not None:
            update_data["active"] = active

        if not update_data:
            return await self.get_project(project_id)

        return await self.repository.update(project_id, **update_data)

    async def delete_project(self, project_id: UUID) -> bool:
        """
        Delete project.

        Args:
            project_id: Project ID

        Returns:
            True if deleted, False if not found
        """
        return await self.repository.delete(project_id)

    async def rotate_project_secret(self, project_id: UUID) -> Optional[Project]:
        """
        Rotate project secret key.

        Args:
            project_id: Project ID

        Returns:
            Updated project or None if not found
        """
        return await self.repository.update(project_id, secret=uuid.uuid4())

    async def verify_project_access(self, project_id: UUID, project: Project) -> Project:
        """
        Verify that project key matches project_id.

        Args:
            project_id: Project ID to verify
            project: Project object from key

        Returns:
            Project object

        Raises:
            HTTPException: If project ID mismatch
        """
        if project.ID != project_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Project ID mismatch"
            )
        return project

    async def get_project_stats(self, project_id: UUID) -> dict:
        """
        Get project statistics (users count, groups count, permissions count).

        Args:
            project_id: Project ID

        Returns:
            Dictionary with stats
        """
        from repositories.user_to_project_repository import UserToProjectRepository
        from repositories.user_group_repository import UserGroupRepository
        from repositories.external_objects_repository import ExternalObjectsRepository
        from repositories.user_permissions_repository import UserPermissionsRepository
        from repositories.group_permissions_repository import GroupPermissionsRepository
        from database.models import UserToProject, UserGroup, ExternalObjects, UserPermissions, GroupPermissions

        user_to_project_repo = UserToProjectRepository(self.session)
        user_group_repo = UserGroupRepository(self.session)
        external_objects_repo = ExternalObjectsRepository(self.session)
        user_permissions_repo = UserPermissionsRepository(self.session)
        group_permissions_repo = GroupPermissionsRepository(self.session)

        # Count users in project
        user_to_projects = await user_to_project_repo.filter(UserToProject.project_id == project_id)
        users_count = len(user_to_projects)

        # Count groups in project
        groups = await user_group_repo.filter(UserGroup.project_id == project_id)
        groups_count = len(groups)

        # Count user permissions directly by project_id (more efficient with new structure)
        user_perms = await user_permissions_repo.filter(
            UserPermissions.project_id == project_id
        )
        user_permissions_count = len(user_perms)
        
        # Count group permissions: get all groups for project, then count their permissions
        groups = await user_group_repo.filter(UserGroup.project_id == project_id)
        group_ids = [group.ID for group in groups]
        
        group_permissions_count = 0
        if group_ids:
            group_perms = await group_permissions_repo.filter(
                GroupPermissions.group_id.in_(group_ids)
            )
            group_permissions_count = len(group_perms)
        
        # Permissions count should only include group permissions
        # User permissions are counted separately in user_permissions_count
        permissions_count = group_permissions_count

        return {
            "users_count": users_count,
            "groups_count": groups_count,
            "permissions_count": permissions_count,
            "user_permissions_count": user_permissions_count
        }















