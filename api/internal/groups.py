"""
Internal API - Group management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from database.session import get_db
from database.models import UserGroup, Project
from repositories.user_group_repository import UserGroupRepository
from repositories.project_repository import ProjectRepository
from auth.key_validators import validate_project_key, validate_master_or_project_key, validate_master_key
from schemas.internal import GroupCreate, GroupUpdate, GroupResponse
import uuid

router = APIRouter(prefix="/api/internal/projects/{project_id}/groups", tags=["internal-groups"])
router_all = APIRouter(prefix="/api/internal/groups", tags=["internal-groups"])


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
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    group_repo = UserGroupRepository(db)

    group = await group_repo.create(
        project_id=project_id,
        name=group_data.name,
        active=group_data.active if group_data.active is not None else True
    )

    return GroupResponse(
        ID=group.ID,
        project_id=group.project_id,
        project_title=None,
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
    sort_by: Optional[str] = Query(None, description="Sort by field (name, project, created_at, ID)"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    auth_result: tuple = Depends(validate_master_or_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of groups with pagination, search and sorting (requires master key or project key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - search: Search string for name (optional)
    - active: Filter by active status (optional)
    - sort_by: Field to sort by - name, project, created_at, ID (optional, default: created_at)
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

    from controllers.group_controller import GroupController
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
    
    # Get project title
    project_repo = ProjectRepository(db)
    project_obj = await project_repo.get_by_id(project_id)
    project_title = project_obj.title if project_obj else None
    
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
            "project_title": project_title,
            "users_count": users_count.get(str(group.ID), 0),
            "permissions_count": permissions_count.get(str(group.ID), 0)
        }
        response_groups.append(GroupResponse(**group_dict))
    
    return response_groups


@router.get("/{group_id}", response_model=GroupResponse)
async def get_group(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    auth_result: tuple = Depends(validate_master_or_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get group information (requires master key or project key).
    """
    from controllers.project_controller import ProjectController
    from repositories.user_to_user_group_repository import UserToUserGroupRepository
    from repositories.group_permissions_repository import GroupPermissionsRepository
    from database.models import UserToUserGroup, GroupPermissions
    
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

    group_repo = UserGroupRepository(db)
    group = await group_repo.get_by_id(group_id)

    if not group or group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    # Get project title
    project_repo = ProjectRepository(db)
    project_obj = await project_repo.get_by_id(project_id)
    project_title = project_obj.title if project_obj else None

    # Get users and permissions counts
    user_to_group_repo = UserToUserGroupRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)
    
    users = await user_to_group_repo.filter(
        UserToUserGroup.group_id == group_id
    )
    permissions = await group_permissions_repo.filter(
        GroupPermissions.group_id == group_id
    )

    return GroupResponse(
        ID=group.ID,
        project_id=group.project_id,
        project_title=project_title,
        name=group.name,
        active=group.active,
        users_count=len(users),
        permissions_count=len(permissions),
        created_at=group.created_at,
        updated_at=group.updated_at
    )


@router.put("/{group_id}", response_model=GroupResponse)
async def update_group(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    group_data: GroupUpdate,
    auth_result: tuple = Depends(validate_master_or_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Update group (requires master key or project key).
    """
    from controllers.project_controller import ProjectController
    from controllers.group_controller import GroupController
    from repositories.project_repository import ProjectRepository
    from repositories.user_to_user_group_repository import UserToUserGroupRepository
    from repositories.group_permissions_repository import GroupPermissionsRepository
    from database.models import UserToUserGroup, GroupPermissions
    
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

    controller = GroupController(db)

    # Verify group exists in project
    group = await controller.get_group(group_id)
    if group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    updated_group = await controller.update_group(
        group_id,
        name=group_data.name,
        active=group_data.active
    )

    # Get project title and counts
    project_repo = ProjectRepository(db)
    project_obj = await project_repo.get_by_id(project_id)
    project_title = project_obj.title if project_obj else None

    user_to_group_repo = UserToUserGroupRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)
    
    users = await user_to_group_repo.filter(
        UserToUserGroup.group_id == group_id
    )
    permissions = await group_permissions_repo.filter(
        GroupPermissions.group_id == group_id
    )

    return GroupResponse(
        ID=updated_group.ID,
        project_id=updated_group.project_id,
        project_title=project_title,
        name=updated_group.name,
        active=updated_group.active,
        users_count=len(users),
        permissions_count=len(permissions),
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
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    group_repo = UserGroupRepository(db)

    # Verify group exists in project
    group = await group_repo.get_by_id(group_id)
    if not group or group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    success = await group_repo.delete(group_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    return {"message": "Group deleted successfully"}


# User-group relationship management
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
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    from repositories.user_to_user_group_repository import UserToUserGroupRepository
    group_repo = UserGroupRepository(db)
    user_to_group_repo = UserToUserGroupRepository(db)

    # Verify group exists in project
    group = await group_repo.get_by_id(group_id)
    if not group or group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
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
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    from repositories.user_to_user_group_repository import UserToUserGroupRepository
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


@router_all.get("", response_model=List[GroupResponse])
async def list_all_groups(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by name"),
    project_id: Optional[uuid.UUID] = Query(None, description="Filter by project_id"),
    active: Optional[bool] = Query(None, description="Filter by active status"),
    sort_by: Optional[str] = Query(None, description="Sort by field (name, project, created_at, ID)"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of all groups across all projects with pagination, search and sorting (requires master key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - search: Search string for name (optional)
    - project_id: Filter by project_id (optional)
    - active: Filter by active status (optional)
    - sort_by: Field to sort by - name, project, created_at, ID (optional, default: created_at)
    - order: Sort order - asc, desc (default: asc)
    """
    from sqlalchemy import select, asc, desc
    from repositories.user_to_user_group_repository import UserToUserGroupRepository
    from repositories.group_permissions_repository import GroupPermissionsRepository
    from database.models import UserToUserGroup, GroupPermissions, Project
    
    # Join with Project table for sorting by project title
    query = select(UserGroup).join(Project, UserGroup.project_id == Project.ID)
    
    # Apply project_id filter
    if project_id is not None:
        query = query.filter(UserGroup.project_id == project_id)
    
    # Apply active filter
    if active is not None:
        query = query.filter(UserGroup.active == active)
    
    # Apply search
    if search:
        query = query.filter(UserGroup.name.ilike(f"%{search}%"))
    
    # Apply sorting
    if sort_by == "name":
        column = UserGroup.name
    elif sort_by == "project":
        column = Project.title  # Sort by project title instead of project_id
    elif sort_by == "created_at":
        column = UserGroup.created_at
    elif sort_by == "ID":
        column = UserGroup.ID
    else:
        column = UserGroup.created_at  # Default to created_at
    
    if order.lower() == "desc":
        query = query.order_by(desc(column))
    else:
        query = query.order_by(asc(column))
    
    # Apply pagination
    query = query.offset(skip).limit(limit)
    
    result = await db.execute(query)
    groups = list(result.scalars().all())
    
    # Get project titles
    project_repo = ProjectRepository(db)
    project_ids = list(set([group.project_id for group in groups]))
    project_lookup = {}
    if project_ids:
        projects = await project_repo.filter(Project.ID.in_(project_ids))
        project_lookup = {str(proj.ID): proj.title for proj in projects}
    
    # Get users and permissions counts for each group
    user_to_group_repo = UserToUserGroupRepository(db)
    group_permissions_repo = GroupPermissionsRepository(db)
    
    group_ids = [group.ID for group in groups]
    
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
    
    # Build response with project_title and counts
    response_groups = []
    for group in groups:
        group_dict = {
            "ID": group.ID,
            "project_id": group.project_id,
            "name": group.name,
            "created_at": group.created_at,
            "updated_at": group.updated_at,
            "project_title": project_lookup.get(str(group.project_id)),
            "active": group.active,
            "users_count": users_count.get(str(group.ID), 0),
            "permissions_count": permissions_count.get(str(group.ID), 0)
        }
        response_groups.append(GroupResponse(**group_dict))
    
    return response_groups


@router.get("/{group_id}/users", response_model=List[dict])
async def list_group_users(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by user name"),
    sort_by: Optional[str] = Query(None, description="Sort by field (name, ID)"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    auth_result: tuple = Depends(validate_master_or_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of users in group with pagination, search and sorting (requires master key or project key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - search: Search string for user name (optional)
    - sort_by: Field to sort by - name, ID (optional, default: ID)
    - order: Sort order - asc, desc (default: asc)
    """
    from controllers.project_controller import ProjectController
    from controllers.group_controller import GroupController
    from repositories.project_repository import ProjectRepository
    from schemas.auth import UserResponse
    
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

    controller = GroupController(db)

    # Verify group exists in project
    group = await controller.get_group(group_id)
    if group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found in this project"
        )

    users = await controller.list_group_users(
        group_id,
        skip=skip,
        limit=limit,
        search=search,
        sort_by=sort_by,
        order=order
    )

    # Get project titles for users
    from repositories.user_repository import UserRepository
    from database.models import User
    user_repo = UserRepository(db)
    
    user_ids = [uuid.UUID(user["ID"]) for user in users]
    if user_ids:
        full_users = await user_repo.filter(User.ID.in_(user_ids))
        user_lookup = {str(user.ID): user for user in full_users}
        
        # Get project titles
        project_repo = ProjectRepository(db)
        project_ids = list(set([user.project_id for user in full_users if user.project_id]))
        project_lookup = {}
        if project_ids:
            projects = await project_repo.filter(Project.ID.in_(project_ids))
            project_lookup = {str(proj.ID): proj.title for proj in projects}
        
        # Build full user responses
        result = []
        for user_dict in users:
            user_id = user_dict["ID"]
            full_user = user_lookup.get(user_id)
            if full_user:
                result.append({
                    "ID": str(full_user.ID),
                    "name": full_user.name,
                    "project_id": str(full_user.project_id) if full_user.project_id else None,
                    "project_title": project_lookup.get(str(full_user.project_id)) if full_user.project_id else None,
                    "active": full_user.active,
                    "created_at": full_user.created_at.isoformat() if full_user.created_at else None,
                    "updated_at": full_user.updated_at.isoformat() if full_user.updated_at else None
                })
            else:
                # Fallback to basic data
                result.append(user_dict)
        
        return result
    
    return users















