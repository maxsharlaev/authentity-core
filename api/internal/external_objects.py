"""
Internal API - External object management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any, Optional
from database.session import get_db
from database.models import ExternalObjects, Project
from repositories.external_objects_repository import ExternalObjectsRepository
from auth.key_validators import validate_project_key, validate_master_or_project_key, validate_master_key
from schemas.internal import ExternalObjectCreate, ExternalObjectResponse
import uuid

router = APIRouter(prefix="/api/internal/projects/{project_id}/external-objects", tags=["internal-external-objects"])
router_all = APIRouter(prefix="/api/internal/external-objects", tags=["internal-external-objects"])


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
        project_title=None,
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
    sort_by: Optional[str] = Query(None, description="Sort by field (title, project, created_at, ID)"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    auth_result: tuple = Depends(validate_master_or_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of external objects with pagination, search and sorting (requires master key or project key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - search: Search string for title (optional)
    - sort_by: Field to sort by - title, ID (optional, default: ID)
    - order: Sort order - asc, desc (default: asc)
    """
    from controllers.project_controller import ProjectController
    project_controller = ProjectController(db)
    master_key_valid, project = auth_result
    
    if master_key_valid:
        # Master key was used - get project by ID
        project = await project_controller.get_project(project_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
    else:
        # Project key was used - verify it matches
        if project.ID != project_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Project ID mismatch"
            )

    from controllers.external_object_controller import ExternalObjectController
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


@router.get("/{obj_id}", response_model=ExternalObjectResponse)
async def get_external_object(
    project_id: uuid.UUID,
    obj_id: uuid.UUID,
    auth_result: tuple = Depends(validate_master_or_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get external object information (requires master key or project key).
    """
    from controllers.project_controller import ProjectController
    from repositories.group_permissions_repository import GroupPermissionsRepository
    from repositories.user_permissions_repository import UserPermissionsRepository
    from repositories.project_repository import ProjectRepository
    from database.models import GroupPermissions, UserPermissions, Project
    
    project_controller = ProjectController(db)
    master_key_valid, project = auth_result
    
    if master_key_valid:
        # Master key was used - get project by ID
        project = await project_controller.get_project(project_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
    else:
        # Project key was used - verify it matches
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

    # Get project title
    project_repo = ProjectRepository(db)
    project_obj = await project_repo.get_by_id(project_id)
    project_title = project_obj.title if project_obj else None

    # Get permissions counts
    group_permissions_repo = GroupPermissionsRepository(db)
    user_permissions_repo = UserPermissionsRepository(db)
    
    group_perms = await group_permissions_repo.filter(
        GroupPermissions.entity_id == obj_id
    )
    user_perms = await user_permissions_repo.filter(
        UserPermissions.entity_id == obj_id
    )

    return ExternalObjectResponse(
        ID=obj.ID,
        project_id=obj.project_id,
        project_title=project_title,
        title=obj.title,
        data=obj.data,
        permissions_count=len(group_perms),
        user_permissions_count=len(user_perms),
        created_at=obj.created_at,
        updated_at=obj.updated_at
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

    # Get project title
    from repositories.project_repository import ProjectRepository
    project_repo = ProjectRepository(db)
    project_obj = await project_repo.get_by_id(project_id)
    project_title = project_obj.title if project_obj else None

    # Get permissions counts
    from repositories.group_permissions_repository import GroupPermissionsRepository
    from repositories.user_permissions_repository import UserPermissionsRepository
    from database.models import GroupPermissions, UserPermissions
    
    group_permissions_repo = GroupPermissionsRepository(db)
    user_permissions_repo = UserPermissionsRepository(db)
    
    group_perms = await group_permissions_repo.filter(
        GroupPermissions.entity_id == obj_id
    )
    user_perms = await user_permissions_repo.filter(
        UserPermissions.entity_id == obj_id
    )

    return ExternalObjectResponse(
        ID=updated_obj.ID,
        project_id=updated_obj.project_id,
        project_title=project_title,
        title=updated_obj.title,
        data=updated_obj.data,
        permissions_count=len(group_perms),
        user_permissions_count=len(user_perms),
        created_at=updated_obj.created_at,
        updated_at=updated_obj.updated_at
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


@router_all.get("", response_model=List[ExternalObjectResponse])
async def list_all_external_objects(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by title"),
    project_id: Optional[uuid.UUID] = Query(None, description="Filter by project_id"),
    sort_by: Optional[str] = Query(None, description="Sort by field (title, project, created_at, ID)"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of all external objects across all projects with pagination, search and sorting (requires master key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - search: Search string for title (optional)
    - project_id: Filter by project_id (optional)
    - sort_by: Field to sort by - title, ID (optional, default: ID)
    - order: Sort order - asc, desc (default: asc)
    """
    from sqlalchemy import select, asc, desc
    from controllers.external_object_controller import ExternalObjectController
    from repositories.group_permissions_repository import GroupPermissionsRepository
    from repositories.user_permissions_repository import UserPermissionsRepository
    from repositories.project_repository import ProjectRepository
    from database.models import GroupPermissions, UserPermissions, Project
    
    # Join with Project table for sorting by project title
    query = select(ExternalObjects).join(Project, ExternalObjects.project_id == Project.ID)
    
    # Apply project_id filter
    if project_id is not None:
        query = query.filter(ExternalObjects.project_id == project_id)
    
    # Apply search
    if search:
        query = query.filter(ExternalObjects.title.ilike(f"%{search}%"))
    
    # Apply sorting
    if sort_by == "title":
        column = ExternalObjects.title
    elif sort_by == "project":
        column = Project.title  # Sort by project title instead of project_id
    elif sort_by == "created_at":
        column = ExternalObjects.created_at
    elif sort_by == "ID":
        column = ExternalObjects.ID
    else:
        column = ExternalObjects.created_at  # Default to created_at

    if order.lower() == "desc":
        query = query.order_by(desc(column))
    else:
        query = query.order_by(asc(column))
    
    # Apply pagination
    query = query.offset(skip).limit(limit)
    
    result = await db.execute(query)
    objects = list(result.scalars().all())
    
    # Get project titles
    project_repo = ProjectRepository(db)
    project_ids = list(set([obj.project_id for obj in objects]))
    project_lookup = {}
    if project_ids:
        projects = await project_repo.filter(Project.ID.in_(project_ids))
        project_lookup = {str(proj.ID): proj.title for proj in projects}
    
    # Get permissions counts for each external object
    group_permissions_repo = GroupPermissionsRepository(db)
    user_permissions_repo = UserPermissionsRepository(db)
    
    object_ids = [obj.ID for obj in objects]
    
    # Count group permissions
    group_perms = await group_permissions_repo.filter(
        GroupPermissions.entity_id.in_(object_ids)
    ) if object_ids else []
    
    # Count user permissions
    user_perms = await user_permissions_repo.filter(
        UserPermissions.entity_id.in_(object_ids)
    ) if object_ids else []
    
    # Build counts per object
    group_perms_count = {}
    user_perms_count = {}
    
    for perm in group_perms:
        entity_id_str = str(perm.entity_id)
        group_perms_count[entity_id_str] = group_perms_count.get(entity_id_str, 0) + 1
    
    for perm in user_perms:
        entity_id_str = str(perm.entity_id)
        user_perms_count[entity_id_str] = user_perms_count.get(entity_id_str, 0) + 1
    
    # Build response with project_title and counts
    response_objects = []
    for obj in objects:
        obj_dict = {
            "ID": obj.ID,
            "project_id": obj.project_id,
            "title": obj.title,
            "data": obj.data,
            "created_at": obj.created_at,
            "updated_at": obj.updated_at,
            "project_title": project_lookup.get(str(obj.project_id)),
            "permissions_count": group_perms_count.get(str(obj.ID), 0),
            "user_permissions_count": user_perms_count.get(str(obj.ID), 0)
        }
        response_objects.append(ExternalObjectResponse(**obj_dict))
    
    return response_objects















