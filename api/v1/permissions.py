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
from schemas.internal import PermissionCreate
from database.models import PermissionsType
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
    group_ids = [group.ID for group in user_groups]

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

        # Get group permissions for entity (optimized: single query for all groups)
        if group_ids:
            from database.models import GroupPermissions
            query = select(GroupPermissions).filter(
                GroupPermissions.group_id.in_(group_ids),
                GroupPermissions.entity_id == entity_id,
                GroupPermissions.item_id.is_(None)
            )
            result = await db.execute(query)
            group_permissions = result.scalars().all()
            
            # Create mapping for quick lookup
            group_map = {group.ID: group for group in user_groups}
            
            for group_perm in group_permissions:
                group = group_map.get(group_perm.group_id)
                if group:
                    permissions.append({
                        "type": "group",
                        "group_id": str(group.ID),
                        "group_name": group.name,
                        "entity_id": str(group_perm.entity_id),
                        "item_id": group_perm.item_id,
                        "permission": group_perm.permissions.value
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

        # Get all group permissions (optimized: single query for all groups)
        if group_ids:
            from database.models import GroupPermissions
            query = select(GroupPermissions).filter(
                GroupPermissions.group_id.in_(group_ids)
            )
            result = await db.execute(query)
            all_group_perms = result.scalars().all()
            
            # Create mapping for quick lookup
            group_map = {group.ID: group for group in user_groups}
            
            for group_perm in all_group_perms:
                group = group_map.get(group_perm.group_id)
                if group:
                    permissions.append({
                        "type": "group",
                        "group_id": str(group.ID),
                        "group_name": group.name,
                        "entity_id": str(group_perm.entity_id),
                        "item_id": group_perm.item_id,
                        "permission": group_perm.permissions.value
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
    group_ids = [group.ID for group in user_groups]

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

        # Get group permissions for entity (optimized: single query for all groups)
        if group_ids:
            from database.models import GroupPermissions
            query = select(GroupPermissions).filter(
                GroupPermissions.group_id.in_(group_ids),
                GroupPermissions.entity_id == entity_id,
                GroupPermissions.item_id.is_(None)
            )
            result = await db.execute(query)
            group_permissions = result.scalars().all()
            
            # Create mapping for quick lookup
            group_map = {group.ID: group for group in user_groups}
            
            for group_perm in group_permissions:
                group = group_map.get(group_perm.group_id)
                if group:
                    permissions.append({
                        "type": "group",
                        "group_id": str(group.ID),
                        "group_name": group.name,
                        "entity_id": str(group_perm.entity_id),
                        "item_id": group_perm.item_id,
                        "permission": group_perm.permissions.value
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

        # Get all group permissions (optimized: single query for all groups)
        if group_ids:
            from database.models import GroupPermissions
            query = select(GroupPermissions).filter(
                GroupPermissions.group_id.in_(group_ids)
            )
            result = await db.execute(query)
            all_group_perms = result.scalars().all()
            
            # Create mapping for quick lookup
            group_map = {group.ID: group for group in user_groups}
            
            for group_perm in all_group_perms:
                group = group_map.get(group_perm.group_id)
                if group:
                    permissions.append({
                        "type": "group",
                        "group_id": str(group.ID),
                        "group_name": group.name,
                        "entity_id": str(group_perm.entity_id),
                        "item_id": group_perm.item_id,
                        "permission": group_perm.permissions.value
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
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    entity_id: Optional[uuid.UUID] = Query(None, description="Filter by entity_id"),
    permissions: Optional[PermissionsType] = Query(None, description="Filter by permissions type"),
    sort_by: Optional[str] = Query(None, description="Sort by field (entity_id, permissions, ID)"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get group permissions with pagination, filtering and sorting (requires project key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - entity_id: Filter by entity_id (optional)
    - permissions: Filter by permissions type (optional)
    - sort_by: Field to sort by - entity_id, permissions, ID (optional, default: ID)
    - order: Sort order - asc, desc (default: asc)
    """
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    from controllers.permission_controller import PermissionController
    from repositories.user_group_repository import UserGroupRepository
    
    user_group_repo = UserGroupRepository(db)

    # Check if group exists in project
    group = await user_group_repo.get_by_id(group_id)
    if not group or group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    # Get group permissions with filtering and sorting
    controller = PermissionController(db)
    group_perms = await controller.get_group_permissions(
        group_id,
        skip=skip,
        limit=limit,
        entity_id=entity_id,
        permissions=permissions,
        sort_by=sort_by,
        order=order
    )

    permissions_list = []
    for perm in group_perms:
        permissions_list.append({
            "ID": str(perm.ID),
            "entity_id": str(perm.entity_id),
            "item_id": perm.item_id,
            "permission": perm.permissions.value,
            "created_at": perm.created_at.isoformat() if perm.created_at else None,
            "updated_at": perm.updated_at.isoformat() if perm.updated_at else None
        })

    return {
        "group_id": str(group_id),
        "group_name": group.name,
        "project_id": str(project_id),
        "permissions": permissions_list
    }


# CRUD operations for permissions (project key)
@router.post("/projects/{project_id}/permissions", response_model=PermissionResponse)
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

    # Validate that entity belongs to this project
    from repositories.external_objects_repository import ExternalObjectsRepository
    external_objects_repo = ExternalObjectsRepository(db)
    external_object = await external_objects_repo.get_by_project_and_id(project_id, perm_data.entity_id)
    if not external_object:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="External object not found in this project"
        )

    if perm_data.user_id:
        # Create user permission
        from repositories.user_permissions_repository import UserPermissionsRepository
        from repositories.user_repository import UserRepository
        user_permissions_repo = UserPermissionsRepository(db)
        user_repo = UserRepository(db)
        
        # Verify user belongs to project
        user = await user_repo.get_by_id(perm_data.user_id)
        if not user or user.project_id != project_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found in project"
            )
        
        perm = await user_permissions_repo.create(
            user_id=perm_data.user_id,
            entity_id=perm_data.entity_id,
            item_id=perm_data.item_id,
            permissions=perm_data.permissions
        )
        
        user = await user_repo.get_by_id(perm_data.user_id)
        
        return PermissionResponse(
            ID=perm.ID,
            entity_id=perm.entity_id,
            entity_title=external_object.title if external_object else None,
            item_id=perm.item_id,
            permissions=perm.permissions,
            user_id=perm.user_id,
            user_name=user.name if user else None,
            group_id=None,
            group_name=None,
            project_id=project_id,
            project_title=project.title if project else None,
            created_at=perm.created_at,
            updated_at=perm.updated_at
        )
    else:
        # Create group permission
        from repositories.group_permissions_repository import GroupPermissionsRepository
        from repositories.user_group_repository import UserGroupRepository
        group_permissions_repo = GroupPermissionsRepository(db)
        group_repo = UserGroupRepository(db)
        
        # Verify group belongs to project
        group = await group_repo.get_by_id(perm_data.group_id)
        if not group or group.project_id != project_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Group not found in project"
            )
        
        perm = await group_permissions_repo.create(
            group_id=perm_data.group_id,
            entity_id=perm_data.entity_id,
            item_id=perm_data.item_id,
            permissions=perm_data.permissions
        )
        
        group = await group_repo.get_by_id(perm_data.group_id)
        
        return PermissionResponse(
            ID=perm.ID,
            entity_id=perm.entity_id,
            entity_title=external_object.title if external_object else None,
            item_id=perm.item_id,
            permissions=perm.permissions,
            user_id=None,
            user_name=None,
            group_id=perm.group_id,
            group_name=group.name if group else None,
            project_id=project_id,
            project_title=project.title if project else None,
            created_at=perm.created_at,
            updated_at=perm.updated_at
        )


@router.get("/projects/{project_id}/permissions", response_model=List[PermissionResponse])
async def list_permissions(
    project_id: uuid.UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    user_id: Optional[uuid.UUID] = Query(None, description="Filter by user_id"),
    group_id: Optional[uuid.UUID] = Query(None, description="Filter by group_id"),
    entity_id: Optional[uuid.UUID] = Query(None, description="Filter by entity_id"),
    permissions: Optional[PermissionsType] = Query(None, description="Filter by permissions type"),
    permission_type: Optional[str] = Query(None, pattern="^(user|group|all)$", description="Filter by permission type: user, group, or all (default: all)"),
    sort_by: Optional[str] = Query(None, description="Sort by field (entity_id, permissions, ID)"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of permissions with pagination, filtering and sorting (requires project key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - user_id: Filter by user_id (optional)
    - group_id: Filter by group_id (optional)
    - entity_id: Filter by entity_id (optional)
    - permissions: Filter by permissions type (optional)
    - permission_type: Filter by permission type - user, group, or all (default: all)
    - sort_by: Field to sort by - entity_id, permissions, ID (optional, default: ID)
    - order: Sort order - asc, desc (default: asc)
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    from controllers.permission_controller import PermissionController
    from repositories.external_objects_repository import ExternalObjectsRepository
    from repositories.user_repository import UserRepository
    from repositories.user_group_repository import UserGroupRepository
    from database.models import ExternalObjects, User, UserGroup
    
    controller = PermissionController(db)
    result = await controller.get_project_permissions(
        project_id,
        skip=skip,
        limit=limit,
        user_id=user_id,
        group_id=group_id,
        entity_id=entity_id,
        permissions=permissions,
        sort_by=sort_by,
        order=order
    )

    # Load related data for readability
    external_objects_repo = ExternalObjectsRepository(db)
    user_repo = UserRepository(db)
    group_repo = UserGroupRepository(db)
    
    # Get all external objects, users, and groups for this project
    external_objects = await external_objects_repo.filter(ExternalObjects.project_id == project_id)
    users = await user_repo.filter(User.project_id == project_id)
    groups = await group_repo.filter(UserGroup.project_id == project_id)
    
    # Create lookup dictionaries
    entity_lookup = {str(obj.ID): obj.title for obj in external_objects}
    user_lookup = {str(user.ID): user.name for user in users}
    group_lookup = {str(group.ID): group.name for group in groups}

    permissions_list = []
    
    # Filter by permission_type if specified
    include_user_perms = permission_type is None or permission_type == "all" or permission_type == "user"
    include_group_perms = permission_type is None or permission_type == "all" or permission_type == "group"
    
    # Combine user and group permissions with readable data
    if include_user_perms:
        for perm in result["user_permissions"]:
            permissions_list.append(PermissionResponse(
                ID=perm.ID,
                entity_id=perm.entity_id,
                entity_title=entity_lookup.get(str(perm.entity_id)),
                item_id=perm.item_id,
                permissions=perm.permissions,
                user_id=perm.user_id,
                user_name=user_lookup.get(str(perm.user_id)),
                group_id=None,
                group_name=None,
                project_id=project_id,
                project_title=project.title if project else None,
                created_at=perm.created_at,
                updated_at=perm.updated_at
            ))
    
    if include_group_perms:
        for perm in result["group_permissions"]:
            permissions_list.append(PermissionResponse(
                ID=perm.ID,
                entity_id=perm.entity_id,
                entity_title=entity_lookup.get(str(perm.entity_id)),
                item_id=perm.item_id,
                permissions=perm.permissions,
                user_id=None,
                user_name=None,
                group_id=perm.group_id,
                group_name=group_lookup.get(str(perm.group_id)),
                project_id=project_id,
                project_title=project.title if project else None,
                created_at=perm.created_at,
                updated_at=perm.updated_at
            ))

    return permissions_list


@router.get("/projects/{project_id}/permissions/{permission_id}", response_model=PermissionResponse)
async def get_permission(
    project_id: uuid.UUID,
    permission_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get permission details (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    from repositories.user_permissions_repository import UserPermissionsRepository
    from repositories.group_permissions_repository import GroupPermissionsRepository
    from repositories.external_objects_repository import ExternalObjectsRepository
    from repositories.user_repository import UserRepository
    from repositories.user_group_repository import UserGroupRepository
    
    user_permissions_repo = UserPermissionsRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)
    external_objects_repo = ExternalObjectsRepository(db)
    user_repo = UserRepository(db)
    group_repo = UserGroupRepository(db)

    # Try to find permission in user permissions first
    user_perm = await user_permissions_repo.get_by_id(permission_id)
    if user_perm:
        # Verify entity belongs to project
        external_object = await external_objects_repo.get_by_id(user_perm.entity_id)
        if external_object and external_object.project_id == project_id:
            user = await user_repo.get_by_id(user_perm.user_id)
            return PermissionResponse(
                ID=user_perm.ID,
                entity_id=user_perm.entity_id,
                entity_title=external_object.title if external_object else None,
                item_id=user_perm.item_id,
                permissions=user_perm.permissions,
                user_id=user_perm.user_id,
                user_name=user.name if user else None,
                group_id=None,
                group_name=None,
                project_id=project_id,
                project_title=project.title if project else None,
                created_at=user_perm.created_at,
                updated_at=user_perm.updated_at
            )

    # Try to find permission in group permissions
    group_perm = await group_permissions_repo.get_by_id(permission_id)
    if group_perm:
        # Verify entity belongs to project
        external_object = await external_objects_repo.get_by_id(group_perm.entity_id)
        if external_object and external_object.project_id == project_id:
            group = await group_repo.get_by_id(group_perm.group_id)
            return PermissionResponse(
                ID=group_perm.ID,
                entity_id=group_perm.entity_id,
                entity_title=external_object.title if external_object else None,
                item_id=group_perm.item_id,
                permissions=group_perm.permissions,
                user_id=None,
                user_name=None,
                group_id=group_perm.group_id,
                group_name=group.name if group else None,
                project_id=project_id,
                project_title=project.title if project else None,
                created_at=group_perm.created_at,
                updated_at=group_perm.updated_at
            )

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Permission not found"
    )


@router.put("/projects/{project_id}/permissions/{permission_id}", response_model=PermissionResponse)
async def update_permission(
    project_id: uuid.UUID,
    permission_id: uuid.UUID,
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

    # Validate that entity belongs to this project
    from repositories.external_objects_repository import ExternalObjectsRepository
    external_objects_repo = ExternalObjectsRepository(db)
    external_object = await external_objects_repo.get_by_project_and_id(project_id, perm_data.entity_id)
    if not external_object:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="External object not found in this project"
        )

    from repositories.user_permissions_repository import UserPermissionsRepository
    from repositories.group_permissions_repository import GroupPermissionsRepository
    from repositories.user_repository import UserRepository
    from repositories.user_group_repository import UserGroupRepository
    
    user_permissions_repo = UserPermissionsRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)
    user_repo = UserRepository(db)
    group_repo = UserGroupRepository(db)

    # Try to find permission in user permissions first
    user_perm = await user_permissions_repo.get_by_id(permission_id)
    if user_perm:
        # Verify entity belongs to project
        if external_object.project_id == project_id:
            updated_perm = await user_permissions_repo.update(
                permission_id,
                entity_id=perm_data.entity_id,
                item_id=perm_data.item_id,
                permissions=perm_data.permissions
            )
            if updated_perm:
                user = await user_repo.get_by_id(updated_perm.user_id)
                return PermissionResponse(
                    ID=updated_perm.ID,
                    entity_id=updated_perm.entity_id,
                    entity_title=external_object.title if external_object else None,
                    item_id=updated_perm.item_id,
                    permissions=updated_perm.permissions,
                    user_id=updated_perm.user_id,
                    user_name=user.name if user else None,
                    group_id=None,
                    group_name=None,
                    project_id=project_id,
                    project_title=project.title if project else None,
                    created_at=updated_perm.created_at,
                    updated_at=updated_perm.updated_at
                )

    # Try to find permission in group permissions
    group_perm = await group_permissions_repo.get_by_id(permission_id)
    if group_perm:
        # Verify entity belongs to project
        if external_object.project_id == project_id:
            updated_perm = await group_permissions_repo.update(
                permission_id,
                entity_id=perm_data.entity_id,
                item_id=perm_data.item_id,
                permissions=perm_data.permissions
            )
            if updated_perm:
                group = await group_repo.get_by_id(updated_perm.group_id)
                return PermissionResponse(
                    ID=updated_perm.ID,
                    entity_id=updated_perm.entity_id,
                    entity_title=external_object.title if external_object else None,
                    item_id=updated_perm.item_id,
                    permissions=updated_perm.permissions,
                    user_id=None,
                    user_name=None,
                    group_id=updated_perm.group_id,
                    group_name=group.name if group else None,
                    project_id=project_id,
                    project_title=project.title if project else None,
                    created_at=updated_perm.created_at,
                    updated_at=updated_perm.updated_at
                )

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Permission not found"
    )


@router.delete("/projects/{project_id}/permissions/{permission_id}")
async def delete_permission(
    project_id: uuid.UUID,
    permission_id: uuid.UUID,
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

    from repositories.user_permissions_repository import UserPermissionsRepository
    from repositories.group_permissions_repository import GroupPermissionsRepository
    
    user_permissions_repo = UserPermissionsRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)

    # Try to delete from user permissions first
    user_perm = await user_permissions_repo.get_by_id(permission_id)
    if user_perm:
        # Verify entity belongs to project
        from repositories.external_objects_repository import ExternalObjectsRepository
        external_objects_repo = ExternalObjectsRepository(db)
        external_object = await external_objects_repo.get_by_id(user_perm.entity_id)
        if external_object and external_object.project_id == project_id:
            success = await user_permissions_repo.delete(permission_id)
            if success:
                return {"message": "Permission deleted successfully"}

    # Try to delete from group permissions
    group_perm = await group_permissions_repo.get_by_id(permission_id)
    if group_perm:
        # Verify entity belongs to project
        from repositories.external_objects_repository import ExternalObjectsRepository
        external_objects_repo = ExternalObjectsRepository(db)
        external_object = await external_objects_repo.get_by_id(group_perm.entity_id)
        if external_object and external_object.project_id == project_id:
            success = await group_permissions_repo.delete(permission_id)
            if success:
                return {"message": "Permission deleted successfully"}

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Permission not found"
    )

