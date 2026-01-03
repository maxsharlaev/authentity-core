"""
Internal API - Permission management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from database.session import get_db
from database.models import Project, GroupPermissions, UserPermissions
from repositories.group_permissions_repository import GroupPermissionsRepository
from repositories.user_permissions_repository import UserPermissionsRepository
from auth.key_validators import validate_project_key
from schemas.internal import PermissionCreate, PermissionResponse
import uuid

router = APIRouter(prefix="/api/internal/projects/{project_id}/permissions", tags=["internal-permissions"])


@router.post("", response_model=PermissionResponse)
async def create_permission(
    project_id: uuid.UUID,
    perm_data: PermissionCreate,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Create permission (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    # Validate that either user_id or group_id is provided, but not both
    if not perm_data.user_id and not perm_data.group_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either user_id or group_id must be provided"
        )

    if perm_data.user_id and perm_data.group_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot provide both user_id and group_id"
        )

    if perm_data.user_id:
        # Create user permission
        user_permissions_repo = UserPermissionsRepository(db)
        perm = await user_permissions_repo.create(
            user_id=perm_data.user_id,
            entity_id=perm_data.entity_id,
            item_id=perm_data.item_id,
            permissions=perm_data.permissions
        )
        return PermissionResponse(
            ID=perm.ID,
            entity_id=perm.entity_id,
            item_id=perm.item_id,
            permissions=perm.permissions,
            user_id=perm.user_id,
            group_id=None
        )
    else:
        # Create group permission
        group_permissions_repo = GroupPermissionsRepository(db)
        perm = await group_permissions_repo.create(
            group_id=perm_data.group_id,
            entity_id=perm_data.entity_id,
            item_id=perm_data.item_id,
            permissions=perm_data.permissions
        )
        return PermissionResponse(
            ID=perm.ID,
            entity_id=perm.entity_id,
            item_id=perm.item_id,
            permissions=perm.permissions,
            user_id=None,
            group_id=perm.group_id
        )


@router.get("", response_model=List[PermissionResponse])
async def list_permissions(
    project_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of permissions (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    user_permissions_repo = UserPermissionsRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)

    # Get all user permissions for users in project
    # Get all group permissions for groups in project
    from repositories.user_group_repository import UserGroupRepository
    from repositories.user_to_project_repository import UserToProjectRepository
    from database.models import UserToProject

    user_to_project_repo = UserToProjectRepository(db)
    group_repo = UserGroupRepository(db)

    # Get all users in project
    user_to_projects = await user_to_project_repo.filter(UserToProject.project_id == project_id)
    user_ids = [utp.user_id for utp in user_to_projects]

    # Get all groups in project
    groups = await group_repo.get_by_project_id(project_id)
    group_ids = [group.ID for group in groups]

    permissions = []

    # Get user permissions
    for user_id in user_ids:
        user_perms = await user_permissions_repo.get_by_user_id(user_id)
        for perm in user_perms:
            permissions.append(PermissionResponse(
                ID=perm.ID,
                entity_id=perm.entity_id,
                item_id=perm.item_id,
                permissions=perm.permissions,
                user_id=perm.user_id,
                group_id=None
            ))

    # Get group permissions
    for group_id in group_ids:
        group_perms = await group_permissions_repo.get_by_group_id(group_id)
        for perm in group_perms:
            permissions.append(PermissionResponse(
                ID=perm.ID,
                entity_id=perm.entity_id,
                item_id=perm.item_id,
                permissions=perm.permissions,
                user_id=None,
                group_id=perm.group_id
            ))

    return permissions


@router.put("/{perm_id}", response_model=PermissionResponse)
async def update_permission(
    project_id: uuid.UUID,
    perm_id: uuid.UUID,
    perm_data: PermissionCreate,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Update permission (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    user_permissions_repo = UserPermissionsRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)

    # Try to find permission in user permissions first
    user_perm = await user_permissions_repo.get_by_id(perm_id)
    if user_perm:
        updated_perm = await user_permissions_repo.update(
            perm_id,
            entity_id=perm_data.entity_id,
            item_id=perm_data.item_id,
            permissions=perm_data.permissions
        )
        if updated_perm:
            return PermissionResponse(
                ID=updated_perm.ID,
                entity_id=updated_perm.entity_id,
                item_id=updated_perm.item_id,
                permissions=updated_perm.permissions,
                user_id=updated_perm.user_id,
                group_id=None
            )

    # Try to find permission in group permissions
    group_perm = await group_permissions_repo.get_by_id(perm_id)
    if group_perm:
        updated_perm = await group_permissions_repo.update(
            perm_id,
            entity_id=perm_data.entity_id,
            item_id=perm_data.item_id,
            permissions=perm_data.permissions
        )
        if updated_perm:
            return PermissionResponse(
                ID=updated_perm.ID,
                entity_id=updated_perm.entity_id,
                item_id=updated_perm.item_id,
                permissions=updated_perm.permissions,
                user_id=None,
                group_id=updated_perm.group_id
            )

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Permission not found"
    )


@router.delete("/{perm_id}")
async def delete_permission(
    project_id: uuid.UUID,
    perm_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete permission (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    user_permissions_repo = UserPermissionsRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)

    # Try to delete from user permissions first
    success = await user_permissions_repo.delete(perm_id)
    if success:
        return {"message": "Permission deleted successfully"}

    # Try to delete from group permissions
    success = await group_permissions_repo.delete(perm_id)
    if success:
        return {"message": "Permission deleted successfully"}

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Permission not found"
    )















