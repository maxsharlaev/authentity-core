"""
External API v1 - Permission endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database.session import get_db
from database.models import User, Token, Project, UserToProject
from auth.auth_dependencies import get_current_user, get_current_project_id
from auth.key_validators import validate_project_key, validate_user_key
from services.permission_service import check_user_permission
from repositories.user_repository import UserRepository
from repositories.user_to_project_repository import UserToProjectRepository
from repositories.user_permissions_repository import UserPermissionsRepository
from repositories.group_permissions_repository import GroupPermissionsRepository
from repositories.user_group_repository import UserGroupRepository
from schemas.permissions import PermissionCheck, PermissionResponse
import uuid
from typing import List, Optional

router = APIRouter(prefix="/api/v1/permissions", tags=["permissions"])


@router.post("/check", response_model=PermissionResponse)
async def check_permission(
    permission_check: PermissionCheck,
    user: User = Depends(get_current_user),
    project_id: uuid.UUID = Depends(get_current_project_id),
    db: AsyncSession = Depends(get_db)
):
    """
    Check user permission (requires user key).
    """
    has_permission = await check_user_permission(
        db=db,
        user_id=user.ID,
        project_id=project_id,
        entity_id=permission_check.entity_id,
        item_id=permission_check.item_id,
        required_permission=permission_check.required_permission
    )

    return PermissionResponse(
        has_permission=has_permission,
        user_id=user.ID,
        project_id=project_id,
        entity_id=permission_check.entity_id,
        item_id=permission_check.item_id
    )


@router.get("/me")
async def get_user_permissions(
    entity_id: Optional[uuid.UUID] = Query(None),
    user: User = Depends(get_current_user),
    project_id: uuid.UUID = Depends(get_current_project_id),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all user permissions or permissions for specific entity.
    """
    user_permissions_repo = UserPermissionsRepository(db)
    user_group_repo = UserGroupRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)

    permissions = []

    # Get user groups
    user_groups = await user_group_repo.get_user_groups(user.ID, project_id)

    # Get user permissions
    if entity_id:
        user_permission = await user_permissions_repo.get_by_user_and_entity(user.ID, entity_id, None)
        if user_permission:
            permissions.append({
                "type": "user",
                "entity_id": str(user_permission.entity_id),
                "item_id": user_permission.item_id,
                "permission": user_permission.permissions.value
            })

        # Get group permissions for entity
        for group in user_groups:
            group_permission = await group_permissions_repo.get_by_group_and_entity(group.ID, entity_id, None)
            if group_permission:
                permissions.append({
                    "type": "group",
                    "group_id": str(group.ID),
                    "group_name": group.name,
                    "entity_id": str(group_permission.entity_id),
                    "item_id": group_permission.item_id,
                    "permission": group_permission.permissions.value
                })
    else:
        # Get all user permissions
        user_perms = await user_permissions_repo.get_by_user_id(user.ID)
        for perm in user_perms:
            permissions.append({
                "type": "user",
                "entity_id": str(perm.entity_id),
                "item_id": perm.item_id,
                "permission": perm.permissions.value
            })

        # Get all group permissions
        for group in user_groups:
            group_perms = await group_permissions_repo.get_by_group_id(group.ID)
            for perm in group_perms:
                permissions.append({
                    "type": "group",
                    "group_id": str(group.ID),
                    "group_name": group.name,
                    "entity_id": str(perm.entity_id),
                    "item_id": perm.item_id,
                    "permission": perm.permissions.value
                })

    return {
        "user_id": str(user.ID),
        "project_id": str(project_id),
        "permissions": permissions
    }


@router.get("/users/{user_id}/permissions")
async def get_user_permissions_by_project_key(
    user_id: uuid.UUID,
    entity_id: Optional[uuid.UUID] = Query(None),
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user permissions (requires project key).
    """
    user_permissions_repo = UserPermissionsRepository(db)
    user_group_repo = UserGroupRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)
    user_repo = UserRepository(db)

    user = await user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    permissions = []

    # Get user groups in project
    user_groups = await user_group_repo.get_user_groups(user.ID, project.ID)

    # Get user permissions
    if entity_id:
        user_permission = await user_permissions_repo.get_by_user_and_entity(user.ID, entity_id, None)
        if user_permission:
            permissions.append({
                "type": "user",
                "entity_id": str(user_permission.entity_id),
                "item_id": user_permission.item_id,
                "permission": user_permission.permissions.value
            })

        # Get group permissions for entity
        for group in user_groups:
            group_permission = await group_permissions_repo.get_by_group_and_entity(group.ID, entity_id, None)
            if group_permission:
                permissions.append({
                    "type": "group",
                    "group_id": str(group.ID),
                    "group_name": group.name,
                    "entity_id": str(group_permission.entity_id),
                    "item_id": group_permission.item_id,
                    "permission": group_permission.permissions.value
                })
    else:
        # Get all user permissions
        user_perms = await user_permissions_repo.get_by_user_id(user.ID)
        for perm in user_perms:
            permissions.append({
                "type": "user",
                "entity_id": str(perm.entity_id),
                "item_id": perm.item_id,
                "permission": perm.permissions.value
            })

        # Get all group permissions
        for group in user_groups:
            group_perms = await group_permissions_repo.get_by_group_id(group.ID)
            for perm in group_perms:
                permissions.append({
                    "type": "group",
                    "group_id": str(group.ID),
                    "group_name": group.name,
                    "entity_id": str(perm.entity_id),
                    "item_id": perm.item_id,
                    "permission": perm.permissions.value
                })

    return {
        "user_id": str(user.ID),
        "project_id": str(project.ID),
        "permissions": permissions
    }


@router.get("/projects/{project_id}/groups/{group_id}/permissions")
async def get_group_permissions(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get group permissions (requires project key).
    """
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    group_permissions_repo = GroupPermissionsRepository(db)
    user_group_repo = UserGroupRepository(db)

    # Check if group exists in project
    group = await user_group_repo.get_by_id(group_id)
    if not group or group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    # Get group permissions
    group_perms = await group_permissions_repo.get_by_group_id(group_id)

    permissions = []
    for perm in group_perms:
        permissions.append({
            "entity_id": str(perm.entity_id),
            "item_id": perm.item_id,
            "permission": perm.permissions.value
        })

    return {
        "group_id": str(group_id),
        "group_name": group.name,
        "project_id": str(project_id),
        "permissions": permissions
    }

