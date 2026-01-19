"""
Internal API - Permission management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from database.session import get_db
from database.models import Project, GroupPermissions, UserPermissions, PermissionsType
from repositories.group_permissions_repository import GroupPermissionsRepository
from repositories.user_permissions_repository import UserPermissionsRepository
from auth.key_validators import validate_project_key, validate_master_or_project_key, validate_master_key
from schemas.internal import PermissionCreate, PermissionResponse
import uuid

router = APIRouter(prefix="/api/internal/projects/{project_id}/permissions", tags=["internal-permissions"])
router_all = APIRouter(prefix="/api/internal/permissions", tags=["internal-permissions"])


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
        # Validate that entity belongs to this project
        from repositories.external_objects_repository import ExternalObjectsRepository
        external_objects_repo = ExternalObjectsRepository(db)
        external_object = await external_objects_repo.get_by_project_and_id(project_id, perm_data.entity_id)
        if not external_object:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="External object not found in this project"
            )
        
        user_permissions_repo = UserPermissionsRepository(db)
        perm = await user_permissions_repo.create(
            user_id=perm_data.user_id,
            entity_id=perm_data.entity_id,
            item_id=perm_data.item_id,
            permissions=perm_data.permissions
        )
        
        # Load related data for readability
        from repositories.external_objects_repository import ExternalObjectsRepository
        from repositories.user_repository import UserRepository
        external_objects_repo = ExternalObjectsRepository(db)
        user_repo = UserRepository(db)
        
        external_object = await external_objects_repo.get_by_id(perm_data.entity_id)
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
        # Validate that entity belongs to this project
        from repositories.external_objects_repository import ExternalObjectsRepository
        external_objects_repo = ExternalObjectsRepository(db)
        external_object = await external_objects_repo.get_by_project_and_id(project_id, perm_data.entity_id)
        if not external_object:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="External object not found in this project"
            )
        
        group_permissions_repo = GroupPermissionsRepository(db)
        perm = await group_permissions_repo.create(
            group_id=perm_data.group_id,
            entity_id=perm_data.entity_id,
            item_id=perm_data.item_id,
            permissions=perm_data.permissions
        )
        
        # Load related data for readability
        from repositories.user_group_repository import UserGroupRepository
        group_repo = UserGroupRepository(db)
        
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


@router.get("", response_model=List[PermissionResponse])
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
    auth_result: tuple = Depends(validate_master_or_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of permissions with pagination, filtering and sorting (requires master key or project key).
    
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

    from controllers.permission_controller import PermissionController
    from repositories.external_objects_repository import ExternalObjectsRepository
    from repositories.user_repository import UserRepository
    from repositories.user_group_repository import UserGroupRepository
    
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
    from database.models import ExternalObjects, User, UserGroup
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

    # Load related data repositories
    from repositories.external_objects_repository import ExternalObjectsRepository
    from repositories.user_repository import UserRepository
    from repositories.user_group_repository import UserGroupRepository
    external_objects_repo = ExternalObjectsRepository(db)
    user_repo = UserRepository(db)
    group_repo = UserGroupRepository(db)
    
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
            # Load related data
            external_object = await external_objects_repo.get_by_id(updated_perm.entity_id)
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
    group_perm = await group_permissions_repo.get_by_id(perm_id)
    if group_perm:
        updated_perm = await group_permissions_repo.update(
            perm_id,
            entity_id=perm_data.entity_id,
            item_id=perm_data.item_id,
            permissions=perm_data.permissions
        )
        if updated_perm:
            # Load related data
            external_object = await external_objects_repo.get_by_id(updated_perm.entity_id)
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


@router_all.get("", response_model=List[PermissionResponse])
async def list_all_permissions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by entity title"),
    project_id: Optional[uuid.UUID] = Query(None, description="Filter by project_id"),
    permissions: Optional[PermissionsType] = Query(None, description="Filter by permissions type"),
    permission_type: Optional[str] = Query(None, pattern="^(user|group|all)$", description="Filter by permission type: user, group, or all (default: all)"),
    sort_by: Optional[str] = Query(None, description="Sort by field (project, entity, created_at, ID)"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of all permissions across all projects with pagination, search, filtering and sorting (requires master key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - search: Search string for entity title (optional)
    - project_id: Filter by project_id (optional)
    - permissions: Filter by permissions type (optional)
    - permission_type: Filter by permission type - user, group, or all (default: all)
    - sort_by: Field to sort by - project, entity, created_at, ID (optional, default: ID)
    - order: Sort order - asc, desc (default: asc)
    """
    from sqlalchemy import select, asc, desc
    from repositories.external_objects_repository import ExternalObjectsRepository
    from repositories.user_repository import UserRepository
    from repositories.user_group_repository import UserGroupRepository
    from repositories.project_repository import ProjectRepository
    from database.models import ExternalObjects, User, UserGroup, Project
    
    # Get all external objects with project info
    external_objects_repo = ExternalObjectsRepository(db)
    project_repo = ProjectRepository(db)
    user_repo = UserRepository(db)
    group_repo = UserGroupRepository(db)
    
    # Build query for external objects with project join
    query = select(ExternalObjects).join(Project, ExternalObjects.project_id == Project.ID)
    
    # Apply project_id filter
    if project_id is not None:
        query = query.filter(ExternalObjects.project_id == project_id)
    
    # Apply search
    if search:
        query = query.filter(ExternalObjects.title.ilike(f"%{search}%"))
    
    # Apply sorting for external objects (for entity sorting)
    if sort_by == "entity":
        column = ExternalObjects.title
    elif sort_by == "project":
        column = Project.title
    elif sort_by == "created_at":
        column = ExternalObjects.created_at
    else:
        column = ExternalObjects.created_at
    
    if order.lower() == "desc":
        query = query.order_by(desc(column))
    else:
        query = query.order_by(asc(column))
    
    result = await db.execute(query)
    external_objects = list(result.scalars().all())
    
    # Get all projects for lookup
    all_projects = await project_repo.filter()
    project_lookup = {str(proj.ID): proj.title for proj in all_projects}
    
    # Get entity lookup
    entity_lookup = {str(obj.ID): obj.title for obj in external_objects}
    entity_ids = [obj.ID for obj in external_objects]
    
    # Filter by permission_type
    include_user_perms = permission_type is None or permission_type == "all" or permission_type == "user"
    include_group_perms = permission_type is None or permission_type == "all" or permission_type == "group"
    
    permissions_list = []
    
    # Get user permissions
    if include_user_perms and entity_ids:
        user_permissions_repo = UserPermissionsRepository(db)
        user_perms_query = select(UserPermissions).filter(UserPermissions.entity_id.in_(entity_ids))
        
        if permissions:
            user_perms_query = user_perms_query.filter(UserPermissions.permissions == permissions)
        
        if sort_by == "created_at":
            if order.lower() == "desc":
                user_perms_query = user_perms_query.order_by(desc(UserPermissions.created_at))
            else:
                user_perms_query = user_perms_query.order_by(asc(UserPermissions.created_at))
        
        user_perms_result = await db.execute(user_perms_query)
        user_perms = list(user_perms_result.scalars().all())
        
        # Get users for lookup
        user_ids = list(set([perm.user_id for perm in user_perms]))
        users = []
        if user_ids:
            users = await user_repo.filter(User.ID.in_(user_ids))
        user_lookup = {str(user.ID): user.name for user in users}
        
        # Get project_id for each permission via external object
        for perm in user_perms:
            entity = next((obj for obj in external_objects if obj.ID == perm.entity_id), None)
            if entity:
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
                    project_id=entity.project_id,
                    project_title=project_lookup.get(str(entity.project_id)),
                    created_at=perm.created_at,
                    updated_at=perm.updated_at
                ))
    
    # Get group permissions
    if include_group_perms and entity_ids:
        group_permissions_repo = GroupPermissionsRepository(db)
        group_perms_query = select(GroupPermissions).filter(GroupPermissions.entity_id.in_(entity_ids))
        
        if permissions:
            group_perms_query = group_perms_query.filter(GroupPermissions.permissions == permissions)
        
        if sort_by == "created_at":
            if order.lower() == "desc":
                group_perms_query = group_perms_query.order_by(desc(GroupPermissions.created_at))
            else:
                group_perms_query = group_perms_query.order_by(asc(GroupPermissions.created_at))
        
        group_perms_result = await db.execute(group_perms_query)
        group_perms = list(group_perms_result.scalars().all())
        
        # Get groups for lookup
        group_ids = list(set([perm.group_id for perm in group_perms]))
        groups = []
        if group_ids:
            groups = await group_repo.filter(UserGroup.ID.in_(group_ids))
        group_lookup = {str(group.ID): group.name for group in groups}
        
        # Get project_id for each permission via external object
        for perm in group_perms:
            entity = next((obj for obj in external_objects if obj.ID == perm.entity_id), None)
            if entity:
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
                    project_id=entity.project_id,
                    project_title=project_lookup.get(str(entity.project_id)),
                    created_at=perm.created_at,
                    updated_at=perm.updated_at
                ))
    
    # Apply client-side sorting for project and entity if needed
    if sort_by == "project":
        permissions_list.sort(key=lambda p: (p.project_title or ""), reverse=(order.lower() == "desc"))
    elif sort_by == "entity":
        permissions_list.sort(key=lambda p: (p.entity_title or ""), reverse=(order.lower() == "desc"))
    
    # Apply pagination
    permissions_list = permissions_list[skip:skip + limit]
    
    return permissions_list












