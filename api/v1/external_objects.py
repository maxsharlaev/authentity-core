"""
External API v1 - External object management endpoints (project key).
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from database.session import get_db
from database.models import ExternalObjects, Project
from auth.key_validators import validate_project_key
from controllers.external_object_controller import ExternalObjectController
from controllers.project_controller import ProjectController
from schemas.internal import ExternalObjectCreate, ExternalObjectResponse
import uuid

router = APIRouter(prefix="/api/v1/projects/{project_id}/external-objects", tags=["v1-external-objects"])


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
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = ExternalObjectController(db)
    obj = await controller.create_external_object(
        project_id=project_id,
        title=obj_data.title,
        data=obj_data.data
    )

    return ExternalObjectResponse(
        ID=obj.ID,
        project_id=obj.project_id,
        project_title=project.title,
        title=obj.title,
        data=obj.data,
        permissions_count=0,
        user_permissions_count=0,
        created_at=obj.created_at,
        updated_at=obj.updated_at
    )


@router.get("", response_model=List[ExternalObjectResponse])
async def list_external_objects(
    project_id: uuid.UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by title"),
    sort_by: Optional[str] = Query(None, description="Sort by field (title, created_at, ID)"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of external objects with pagination, search and sorting (requires project key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - search: Search string for title (optional)
    - sort_by: Field to sort by - title, created_at, ID (optional, default: ID)
    - order: Sort order - asc, desc (default: asc)
    """
    # Verify project key matches project_id
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = ExternalObjectController(db)
    objects = await controller.list_project_external_objects(
        project_id,
        skip=skip,
        limit=limit,
        search=search,
        sort_by=sort_by,
        order=order
    )

    return [
        ExternalObjectResponse.model_validate(obj)
        for obj in objects
    ]


@router.get("/{object_id}", response_model=ExternalObjectResponse)
async def get_external_object(
    project_id: uuid.UUID,
    object_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get external object information (requires project key).
    """
    # Verify project key matches project_id
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = ExternalObjectController(db)
    obj = await controller.get_external_object(object_id, project_id)

    if not obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="External object not found"
        )

    # Get permissions counts
    from repositories.group_permissions_repository import GroupPermissionsRepository
    from repositories.user_permissions_repository import UserPermissionsRepository
    from database.models import GroupPermissions, UserPermissions
    
    group_permissions_repo = GroupPermissionsRepository(db)
    user_permissions_repo = UserPermissionsRepository(db)
    
    group_perms = await group_permissions_repo.filter(
        GroupPermissions.entity_id == object_id
    )
    user_perms = await user_permissions_repo.filter(
        UserPermissions.entity_id == object_id
    )

    return ExternalObjectResponse(
        ID=obj.ID,
        project_id=obj.project_id,
        project_title=project.title,
        title=obj.title,
        data=obj.data,
        permissions_count=len(group_perms),
        user_permissions_count=len(user_perms),
        created_at=obj.created_at,
        updated_at=obj.updated_at
    )


@router.put("/{object_id}", response_model=ExternalObjectResponse)
async def update_external_object(
    project_id: uuid.UUID,
    object_id: uuid.UUID,
    obj_data: ExternalObjectCreate,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Update external object (requires project key).
    """
    # Verify project key matches project_id
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = ExternalObjectController(db)
    obj = await controller.get_external_object(object_id, project_id)

    if not obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="External object not found"
        )

    updated_obj = await controller.update_external_object(
        object_id,
        project_id,
        title=obj_data.title,
        data=obj_data.data
    )

    if not updated_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="External object not found"
        )

    # Get permissions counts
    from repositories.group_permissions_repository import GroupPermissionsRepository
    from repositories.user_permissions_repository import UserPermissionsRepository
    from database.models import GroupPermissions, UserPermissions
    
    group_permissions_repo = GroupPermissionsRepository(db)
    user_permissions_repo = UserPermissionsRepository(db)
    
    group_perms = await group_permissions_repo.filter(
        GroupPermissions.entity_id == object_id
    )
    user_perms = await user_permissions_repo.filter(
        UserPermissions.entity_id == object_id
    )

    return ExternalObjectResponse(
        ID=updated_obj.ID,
        project_id=updated_obj.project_id,
        project_title=project.title,
        title=updated_obj.title,
        data=updated_obj.data,
        permissions_count=len(group_perms),
        user_permissions_count=len(user_perms),
        created_at=updated_obj.created_at,
        updated_at=updated_obj.updated_at
    )


@router.delete("/{object_id}")
async def delete_external_object(
    project_id: uuid.UUID,
    object_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete external object (requires project key).
    """
    # Verify project key matches project_id
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = ExternalObjectController(db)
    obj = await controller.get_external_object(object_id, project_id)

    if not obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="External object not found"
        )

    success = await controller.delete_external_object(object_id, project_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="External object not found"
        )

    return {"message": "External object deleted successfully"}

