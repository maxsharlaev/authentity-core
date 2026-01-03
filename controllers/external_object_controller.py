"""
Controller for external object management.
"""
from typing import List, Optional, Dict, Any
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from database.models import ExternalObjects
from repositories.external_objects_repository import ExternalObjectsRepository
from controllers.base_controller import BaseController


class ExternalObjectController(BaseController[ExternalObjects]):
    """Controller for external object operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(session)
        self.repository = ExternalObjectsRepository(session)

    async def create_external_object(self, project_id: UUID, title: str, data: Optional[Dict[str, Any]] = None) -> ExternalObjects:
        """
        Create a new external object.

        Args:
            project_id: Project ID
            title: Object title
            data: Object data (optional)

        Returns:
            Created external object
        """
        obj = await self.repository.create(
            project_id=project_id,
            title=title,
            data=data
        )
        return obj

    async def get_external_object(self, obj_id: UUID, project_id: UUID) -> ExternalObjects:
        """
        Get external object by ID and project.

        Args:
            obj_id: External object ID
            project_id: Project ID

        Returns:
            External object

        Raises:
            HTTPException: If object not found
        """
        obj = await self.repository.get_by_project_and_id(project_id, obj_id)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="External object not found"
            )
        return obj

    async def list_project_external_objects(self, project_id: UUID) -> List[ExternalObjects]:
        """
        Get list of external objects in project.

        Args:
            project_id: Project ID

        Returns:
            List of external objects
        """
        return await self.repository.get_by_project_id(project_id)

    async def update_external_object(self, obj_id: UUID, project_id: UUID, title: Optional[str] = None, data: Optional[Dict[str, Any]] = None) -> ExternalObjects:
        """
        Update external object.

        Args:
            obj_id: External object ID
            project_id: Project ID
            title: New object title (optional)
            data: New object data (optional)

        Returns:
            Updated external object

        Raises:
            HTTPException: If object not found
        """
        # Verify object exists in project
        obj = await self.repository.get_by_project_and_id(project_id, obj_id)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="External object not found"
            )

        update_data = {}
        if title is not None:
            update_data["title"] = title
        if data is not None:
            update_data["data"] = data

        if not update_data:
            return obj

        updated_obj = await self.repository.update(obj_id, **update_data)
        if not updated_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="External object not found"
            )
        return updated_obj

    async def delete_external_object(self, obj_id: UUID, project_id: UUID) -> bool:
        """
        Delete external object.

        Args:
            obj_id: External object ID
            project_id: Project ID

        Returns:
            True if deleted, False if not found

        Raises:
            HTTPException: If object not found
        """
        # Verify object exists in project
        obj = await self.repository.get_by_project_and_id(project_id, obj_id)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="External object not found"
            )

        return await self.repository.delete(obj_id)















