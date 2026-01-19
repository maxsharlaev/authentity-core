"""
External API v1 - Group management endpoints (project key).
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from database.session import get_db
from database.models import UserGroup, Project
from auth.key_validators import validate_project_key
from controllers.group_controller import GroupController
from controllers.project_controller import ProjectController
from schemas.internal import GroupCreate, GroupUpdate, GroupResponse
from schemas.auth import UserResponse
import uuid

router = APIRouter(prefix="/api/v1/projects/{project_id}/groups", tags=["v1-groups"])


@router.post("", response_model=GroupResponse)
async def create_group(
    project_id: uuid.UUID,
    group_data: GroupCreate,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Create group (requires project key).
    """
    # Verify project key matches project_id
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = GroupController(db)
    group = await controller.create_group(
        project_id=project_id,
        name=group_data.name,
        active=group_data.active if group_data.active is not None else True
    )

    return GroupResponse(
        ID=group.ID,
        project_id=group.project_id,
        project_title=project.title,
        name=group.name,
        active=group.active,
        users_count=0,
        permissions_count=0,
        created_at=group.created_at,
        updated_at=group.updated_at
    )


@router.get("", response_model=List[GroupResponse])
async def list_groups(
    project_id: uuid.UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by name"),
    active: Optional[bool] = Query(None, description="Filter by active status"),
    sort_by: Optional[str] = Query(None, description="Sort by field (name, created_at, ID)"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of groups with pagination, search and sorting (requires project key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - search: Search string for name (optional)
    - active: Filter by active status (optional)
    - sort_by: Field to sort by - name, created_at, ID (optional, default: created_at)
    - order: Sort order - asc, desc (default: asc)
    """
    # Verify project key matches project_id
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = GroupController(db)
    groups = await controller.list_project_groups(
        project_id,
        skip=skip,
        limit=limit,
        search=search,
        active=active,
        sort_by=sort_by,
        order=order
    )

    # Get users and permissions counts for each group
    from repositories.user_to_user_group_repository import UserToUserGroupRepository
    from repositories.group_permissions_repository import GroupPermissionsRepository
    from database.models import UserToUserGroup, GroupPermissions
    
    group_ids = [group.ID for group in groups]
    user_to_group_repo = UserToUserGroupRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)
    
    # Count users per group
    user_to_groups = await user_to_group_repo.filter(
        UserToUserGroup.group_id.in_(group_ids)
    ) if group_ids else []
    
    # Count permissions per group
    group_perms = await group_permissions_repo.filter(
        GroupPermissions.group_id.in_(group_ids)
    ) if group_ids else []
    
    # Build counts per group
    users_count = {}
    permissions_count = {}
    
    for utg in user_to_groups:
        group_id_str = str(utg.group_id)
        users_count[group_id_str] = users_count.get(group_id_str, 0) + 1
    
    for perm in group_perms:
        group_id_str = str(perm.group_id)
        permissions_count[group_id_str] = permissions_count.get(group_id_str, 0) + 1

    # Build response with counts
    response_groups = []
    for group in groups:
        group_dict = {
            "ID": group.ID,
            "project_id": group.project_id,
            "name": group.name,
            "active": group.active,
            "created_at": group.created_at,
            "updated_at": group.updated_at,
            "project_title": project.title,
            "users_count": users_count.get(str(group.ID), 0),
            "permissions_count": permissions_count.get(str(group.ID), 0)
        }
        response_groups.append(GroupResponse(**group_dict))
    
    return response_groups


@router.get("/{group_id}", response_model=GroupResponse)
async def get_group(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get group information (requires project key).
    """
    # Verify project key matches project_id
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = GroupController(db)
    group = await controller.get_group(group_id)

    if group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    # Get users and permissions counts
    from repositories.user_to_user_group_repository import UserToUserGroupRepository
    from repositories.group_permissions_repository import GroupPermissionsRepository
    from database.models import UserToUserGroup, GroupPermissions
    
    user_to_group_repo = UserToUserGroupRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)
    
    user_to_groups = await user_to_group_repo.filter(
        UserToUserGroup.group_id == group_id
    )
    group_perms = await group_permissions_repo.filter(
        GroupPermissions.group_id == group_id
    )

    return GroupResponse(
        ID=group.ID,
        project_id=group.project_id,
        project_title=project.title,
        name=group.name,
        active=group.active,
        users_count=len(user_to_groups),
        permissions_count=len(group_perms),
        created_at=group.created_at,
        updated_at=group.updated_at
    )


@router.put("/{group_id}", response_model=GroupResponse)
async def update_group(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    group_data: GroupUpdate,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Update group (requires project key).
    """
    # Verify project key matches project_id
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = GroupController(db)
    group = await controller.get_group(group_id)

    if group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    update_data = {}
    if group_data.name is not None:
        update_data["name"] = group_data.name
    if group_data.active is not None:
        update_data["active"] = group_data.active

    updated_group = await controller.update_group(group_id, **update_data)

    if not updated_group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    # Get users and permissions counts
    from repositories.user_to_user_group_repository import UserToUserGroupRepository
    from repositories.group_permissions_repository import GroupPermissionsRepository
    from database.models import UserToUserGroup, GroupPermissions
    
    user_to_group_repo = UserToUserGroupRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)
    
    user_to_groups = await user_to_group_repo.filter(
        UserToUserGroup.group_id == group_id
    )
    group_perms = await group_permissions_repo.filter(
        GroupPermissions.group_id == group_id
    )

    return GroupResponse(
        ID=updated_group.ID,
        project_id=updated_group.project_id,
        project_title=project.title,
        name=updated_group.name,
        active=updated_group.active,
        users_count=len(user_to_groups),
        permissions_count=len(group_perms),
        created_at=updated_group.created_at,
        updated_at=updated_group.updated_at
    )


@router.delete("/{group_id}")
async def delete_group(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete group (requires project key).
    """
    # Verify project key matches project_id
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = GroupController(db)
    group = await controller.get_group(group_id)

    if group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    success = await controller.delete_group(group_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    return {"message": "Group deleted successfully"}


@router.post("/{group_id}/users/{user_id}")
async def add_user_to_group(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    user_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Add user to group (requires project key).
    """
    # Verify project key matches project_id
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    from repositories.user_to_user_group_repository import UserToUserGroupRepository
    from repositories.user_group_repository import UserGroupRepository
    from repositories.user_repository import UserRepository
    
    group_repo = UserGroupRepository(db)
    user_to_group_repo = UserToUserGroupRepository(db)
    user_repo = UserRepository(db)

    # Verify group exists in project
    group = await group_repo.get_by_id(group_id)
    if not group or group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    # Verify user exists in project
    user = await user_repo.get_by_id(user_id)
    if not user or user.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found in project"
        )

    # Check if relationship already exists
    existing = await user_to_group_repo.get_by_user_and_group(user_id, group_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already in group"
        )

    # Create relationship
    user_to_group = await user_to_group_repo.create(
        user_id=user_id,
        group_id=group_id
    )

    return {"message": "User added to group successfully", "user_to_group_id": str(user_to_group.ID)}


@router.delete("/{group_id}/users/{user_id}")
async def remove_user_from_group(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    user_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Remove user from group (requires project key).
    """
    # Verify project key matches project_id
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    from repositories.user_to_user_group_repository import UserToUserGroupRepository
    from repositories.user_group_repository import UserGroupRepository
    
    group_repo = UserGroupRepository(db)
    user_to_group_repo = UserToUserGroupRepository(db)

    # Verify group exists in project
    group = await group_repo.get_by_id(group_id)
    if not group or group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    # Get relationship
    user_to_group = await user_to_group_repo.get_by_user_and_group(user_id, group_id)
    if not user_to_group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found in group"
        )

    await user_to_group_repo.delete(user_to_group.ID)

    return {"message": "User removed from group successfully"}


@router.get("/{group_id}/users", response_model=List[Dict[str, Any]])
async def list_group_users(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by user name"),
    sort_by: Optional[str] = Query(None, description="Sort by field (name, ID)"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of users in group with pagination, search and sorting (requires project key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - search: Search string for user name (optional)
    - sort_by: Field to sort by - name, ID (optional, default: ID)
    - order: Sort order - asc, desc (default: asc)
    """
    # Verify project key matches project_id
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = GroupController(db)
    users = await controller.list_group_users(
        group_id,
        skip=skip,
        limit=limit,
        search=search,
        sort_by=sort_by,
        order=order
    )

    # list_group_users returns List[dict], so we can return it directly
    return users

