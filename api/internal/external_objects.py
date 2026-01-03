"""
Internal API - External object management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any
from database.session import get_db
from database.models import ExternalObjects, Project
from repositories.external_objects_repository import ExternalObjectsRepository
from auth.key_validators import validate_project_key
from schemas.internal import ExternalObjectCreate, ExternalObjectResponse
import uuid

router = APIRouter(prefix="/api/internal/projects/{project_id}/external-objects", tags=["internal-external-objects"])


@router.post("", response_model=ExternalObjectResponse)
async def create_external_object(
    project_id: uuid.UUID,
    obj_data: ExternalObjectCreate,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Create external object (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    external_objects_repo = ExternalObjectsRepository(db)

    obj = await external_objects_repo.create(
        project_id=project_id,
        title=obj_data.title,
        data=obj_data.data
    )

    return ExternalObjectResponse(
        ID=obj.ID,
        project_id=obj.project_id,
        title=obj.title,
        data=obj.data
    )


@router.get("", response_model=List[ExternalObjectResponse])
async def list_external_objects(
    project_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of external objects (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    external_objects_repo = ExternalObjectsRepository(db)
    objects = await external_objects_repo.get_by_project_id(project_id)

    return [
        ExternalObjectResponse(
            ID=obj.ID,
            project_id=obj.project_id,
            title=obj.title,
            data=obj.data
        )
        for obj in objects
    ]


@router.get("/{obj_id}", response_model=ExternalObjectResponse)
async def get_external_object(
    project_id: uuid.UUID,
    obj_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get external object information (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    external_objects_repo = ExternalObjectsRepository(db)
    obj = await external_objects_repo.get_by_project_and_id(project_id, obj_id)

    if not obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="External object not found"
        )

    return ExternalObjectResponse(
        ID=obj.ID,
        project_id=obj.project_id,
        title=obj.title,
        data=obj.data
    )


@router.put("/{obj_id}", response_model=ExternalObjectResponse)
async def update_external_object(
    project_id: uuid.UUID,
    obj_id: uuid.UUID,
    obj_data: ExternalObjectCreate,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Update external object (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    external_objects_repo = ExternalObjectsRepository(db)

    # Verify object exists in project
    obj = await external_objects_repo.get_by_project_and_id(project_id, obj_id)
    if not obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="External object not found"
        )

    updated_obj = await external_objects_repo.update(
        obj_id,
        title=obj_data.title,
        data=obj_data.data
    )

    if not updated_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="External object not found"
        )

    return ExternalObjectResponse(
        ID=updated_obj.ID,
        project_id=updated_obj.project_id,
        title=updated_obj.title,
        data=updated_obj.data
    )


@router.delete("/{obj_id}")
async def delete_external_object(
    project_id: uuid.UUID,
    obj_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete external object (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    external_objects_repo = ExternalObjectsRepository(db)

    # Verify object exists in project
    obj = await external_objects_repo.get_by_project_and_id(project_id, obj_id)
    if not obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="External object not found"
        )

    success = await external_objects_repo.delete(obj_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="External object not found"
        )

    return {"message": "External object deleted successfully"}















