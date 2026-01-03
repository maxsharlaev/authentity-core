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

    async def create_project(self, title: str) -> Project:
        """
        Create a new project.

        Args:
            title: Project title

        Returns:
            Created project
        """
        project = await self.repository.create(
            title=title,
            secret=uuid.uuid4()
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

    async def list_projects(self, skip: int = 0, limit: int = 100) -> List[Project]:
        """
        Get list of all projects.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to retrieve

        Returns:
            List of projects
        """
        return await self.repository.get_all(skip=skip, limit=limit)

    async def update_project(self, project_id: UUID, title: Optional[str] = None) -> Optional[Project]:
        """
        Update project.

        Args:
            project_id: Project ID
            title: New project title (optional)

        Returns:
            Updated project or None if not found
        """
        update_data = {}
        if title is not None:
            update_data["title"] = title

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















