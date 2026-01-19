"""
Internal API - User management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from database.session import get_db
from database.models import User, Project, UserPermissions
from auth.key_validators import validate_master_key, validate_project_key, validate_master_or_project_key
from controllers.user_controller import UserController
from controllers.project_controller import ProjectController
from schemas.auth import UserCreate, UserUpdate, UserResponse
from schemas import project, internal
from schemas.authorization_request import AuthorizationRequestResponse
import uuid

router = APIRouter(prefix="/api/internal/users", tags=["internal-users"])


@router.get("/master-info", response_model=UserResponse)
async def get_master_admin_info(
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get master administrator info (virtual user for master key authentication).
    """
    # Return a virtual admin user for master key authentication
    from uuid import UUID
    return UserResponse(
        ID=UUID('00000000-0000-0000-0000-000000000000'),  # Special UUID for master admin
        name="Master Administrator"
    )


@router.post("", response_model=UserResponse)
async def create_zero_user(
    user_data: UserCreate,
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Create zero user (system administrator) with project_id = NULL (requires master key).
    """
    controller = UserController(db)
    user = await controller.create_zero_user(user_data.name, user_data.password)
    # Update active status if provided
    if user_data.active is not None and user_data.active != user.active:
        user = await controller.update_user(user.ID, active=user_data.active)

    return UserResponse(
        ID=user.ID,
        name=user.name,
        project_id=user.project_id,
        project_title=None,  # Zero users don't have projects
        active=user.active,
        data=user.data,
        created_at=user.created_at,
        updated_at=user.updated_at
    )


@router.get("", response_model=List[UserResponse])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by name"),
    project_id: Optional[str] = Query(None, description="Filter by project_id (UUID for project users, 'null' for zero users)"),
    active: Optional[bool] = Query(None, description="Filter by active status"),
    sort_by: Optional[str] = Query(None, description="Sort by field (name, project, created_at, ID)"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of all users with pagination, search, filter and sorting (requires master key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - search: Search string for name (optional)
    - project_id: Filter by project_id - None for zero users, UUID for project users (optional)
    - active: Filter by active status - True for active, False for inactive (optional)
    - sort_by: Field to sort by - name, ID (optional, default: ID)
    - order: Sort order - asc, desc (default: asc)
    """
    controller = UserController(db)
    
    # Handle project_id filter
    # If project_id is 'null' (string), filter for zero users (project_id IS NULL)
    # If project_id is a UUID string, parse it and filter by that UUID
    # If project_id is None, don't filter by project
    filter_project_id = None
    filter_zero_users = False
    
    if project_id is not None:
        if project_id.lower() == 'null':
            # Explicitly filter for zero users
            filter_zero_users = True
        else:
            # Parse UUID and filter by project_id
            try:
                filter_project_id = uuid.UUID(project_id)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid project_id format"
                )
    
    users = await controller.list_users(
        skip=skip,
        limit=limit,
        search=search,
        project_id=filter_project_id,
        filter_zero_users=filter_zero_users,
        active=active,
        sort_by=sort_by,
        order=order
    )

    # Get project titles for users with project_id
    project_ids = [user.project_id for user in users if user.project_id]
    project_lookup = {}
    if project_ids:
        from repositories.project_repository import ProjectRepository
        project_repo = ProjectRepository(db)
        projects = await project_repo.filter(Project.ID.in_(project_ids))
        project_lookup = {str(proj.ID): proj.title for proj in projects}

    return [
        UserResponse(
            ID=user.ID,
            name=user.name,
            project_id=user.project_id,
            project_title=project_lookup.get(str(user.project_id)) if user.project_id else None,
            active=user.active,
            data=user.data,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
        for user in users
    ]


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: uuid.UUID,
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user information (requires master key).
    """
    controller = UserController(db)
    user = await controller.get_user(user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Get project title if user has project_id
    project_title = None
    if user.project_id:
        from repositories.project_repository import ProjectRepository
        project_repo = ProjectRepository(db)
        proj = await project_repo.get_by_id(user.project_id)
        project_title = proj.title if proj else None

    return UserResponse(
        ID=user.ID,
        name=user.name,
        project_id=user.project_id,
        project_title=project_title,
        active=user.active,
        data=user.data,
        created_at=user.created_at,
        updated_at=user.updated_at
    )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: uuid.UUID,
    user_data: UserUpdate,
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Update user (requires master key).
    """
    controller = UserController(db)
    updated_user = await controller.update_user(
        user_id,
        name=user_data.name,
        password=user_data.password,
        active=user_data.active
    )

    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Get project title if user has project_id
    project_title = None
    if updated_user.project_id:
        from repositories.project_repository import ProjectRepository
        project_repo = ProjectRepository(db)
        proj = await project_repo.get_by_id(updated_user.project_id)
        project_title = proj.title if proj else None

    return UserResponse(
        ID=updated_user.ID,
        name=updated_user.name,
        project_id=updated_user.project_id,
        project_title=project_title,
        active=updated_user.active,
        data=updated_user.data,
        created_at=updated_user.created_at,
        updated_at=updated_user.updated_at
    )


@router.delete("/{user_id}")
async def delete_user(
    user_id: uuid.UUID,
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete user (requires master key).
    """
    controller = UserController(db)
    success = await controller.delete_user(user_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return {"message": "User deleted successfully"}


@router.get("/{user_id}/tokens")
async def get_user_tokens(
    user_id: uuid.UUID,
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all tokens for a user (requires master key).
    Returns tokens with project information.
    """
    from repositories.token_repository import TokenRepository
    from repositories.user_to_project_repository import UserToProjectRepository
    from repositories.project_repository import ProjectRepository
    from database.models import Token, UserToProject
    
    # Verify user exists
    controller = UserController(db)
    user = await controller.get_user(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get all user-to-project relationships for this user
    user_to_project_repo = UserToProjectRepository(db)
    user_to_projects = await user_to_project_repo.filter(UserToProject.user_id == user_id)
    
    if not user_to_projects:
        return []
    
    # Get all tokens for these relationships
    token_repo = TokenRepository(db)
    project_repo = ProjectRepository(db)
    
    all_tokens = []
    for utp in user_to_projects:
        tokens = await token_repo.get_by_user_to_project_id(utp.ID)
        
        # Get project information
        project = await project_repo.get_by_id(utp.project_id)
        
        for token in tokens:
            all_tokens.append({
                "ID": str(token.ID),
                "token": token.token,
                "project_id": str(utp.project_id),
                "project_title": project.title if project else None,
                "expires_at": token.expires_at.isoformat() if token.expires_at else None,
                "created_at": token.created_at.isoformat() if token.created_at else None,
            })
    
    # Sort by created_at descending (newest first)
    all_tokens.sort(key=lambda x: x["created_at"] or "", reverse=True)
    
    return all_tokens


@router.get("/{user_id}/authorization-requests", response_model=List[AuthorizationRequestResponse])
async def get_user_authorization_requests(
    user_id: uuid.UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = Query(None, description="Filter by status (success, failed, pending, expired)"),
    provider_type: Optional[str] = Query(None, description="Filter by provider type (password, oauth, external)"),
    sort_by: Optional[str] = Query(None, description="Sort by field (created_at, status, ID)"),
    order: str = Query("desc", pattern="^(asc|desc)$", description="Sort order"),
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of authorization requests for user with pagination, filtering and sorting (requires master key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - status: Filter by status (optional)
    - provider_type: Filter by provider type (optional)
    - sort_by: Field to sort by - created_at, status, ID (optional, default: created_at)
    - order: Sort order - asc, desc (default: desc)
    """
    from repositories.authorization_request_repository import AuthorizationRequestRepository
    from repositories.user_repository import UserRepository
    from repositories.project_repository import ProjectRepository
    from database.models import AuthorizationRequest, AuthStatus, AuthProviderType, User, Project
    from sqlalchemy import select, asc, desc
    
    # Verify user exists
    controller = UserController(db)
    user = await controller.get_user(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    auth_req_repo = AuthorizationRequestRepository(db)
    project_repo = ProjectRepository(db)
    
    # Build query
    query = select(AuthorizationRequest).filter(AuthorizationRequest.user_id == user_id)
    
    # Apply filters
    if status:
        try:
            status_enum = AuthStatus(status)
            query = query.filter(AuthorizationRequest.status == status_enum)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status: {status}. Must be one of: success, failed, pending, expired"
            )
    
    if provider_type:
        try:
            provider_enum = AuthProviderType(provider_type)
            query = query.filter(AuthorizationRequest.provider_type == provider_enum)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid provider_type: {provider_type}. Must be one of: password, oauth, external"
            )
    
    # Apply sorting
    if sort_by == "status":
        column = AuthorizationRequest.status
    elif sort_by == "created_at":
        column = AuthorizationRequest.created_at
    elif sort_by == "ID":
        column = AuthorizationRequest.ID
    else:
        column = AuthorizationRequest.created_at  # Default
    
    if order.lower() == "desc":
        query = query.order_by(desc(column))
    else:
        query = query.order_by(asc(column))
    
    # Apply pagination
    query = query.offset(skip).limit(limit)
    
    result = await db.execute(query)
    auth_requests = list(result.scalars().all())
    
    # Get project titles for readability
    project_ids = list(set([req.project_id for req in auth_requests]))
    projects = []
    if project_ids:
        projects = await project_repo.filter(Project.ID.in_(project_ids))
    project_lookup = {str(proj.ID): proj.title for proj in projects}
    
    # Build response
    requests_list = []
    for req in auth_requests:
        requests_list.append(AuthorizationRequestResponse(
            ID=req.ID,
            verification_id=req.verification_id,
            username=req.username,
            project_id=req.project_id,
            project_title=project_lookup.get(str(req.project_id)),
            provider_type=req.provider_type.value,
            provider_name=req.provider_name,
            status=req.status.value,
            status2fa=req.status2fa.value,
            data=req.data,
            user_id=req.user_id,
            user_name=user.name,  # We already know it's this user
            ip_address=req.ip_address,
            expires_at=req.expires_at,
            created_at=req.created_at,
            updated_at=req.updated_at
        ))
    
    return requests_list


# Project user management endpoints
@router.post("/projects/{project_id}/users", response_model=UserResponse)
async def create_project_user(
    project_id: uuid.UUID,
    user_data: UserCreate,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Create project user (requires project key).
    User will have project_id = project_id and be automatically added to project.
    """
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = UserController(db)
    user = await controller.create_project_user(user_data.name, user_data.password, project_id)

    # Update active status and data if provided
    update_data = {}
    if user_data.active is not None:
        update_data["active"] = user_data.active
    if user_data.data is not None:
        update_data["data"] = user_data.data
    
    if update_data:
        user = await controller.update_user(user.ID, **update_data)

    # Get project title
    project_title = project.title if project else None

    return UserResponse(
        ID=user.ID,
        name=user.name,
        project_id=user.project_id,
        project_title=project_title,
        active=user.active,
        data=user.data,
        created_at=user.created_at,
        updated_at=user.updated_at
    )


@router.get("/projects/{project_id}/users", response_model=List[UserResponse])
async def list_project_users(
    project_id: uuid.UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by name"),
    sort_by: Optional[str] = Query(None, description="Sort by field (name, project, created_at, ID)"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    auth_result: tuple = Depends(validate_master_or_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of project users with pagination, search and sorting (requires master key or project key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - search: Search string for name (optional)
    - sort_by: Field to sort by - name, ID (optional, default: ID)
    - order: Sort order - asc, desc (default: asc)
    """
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
        project = await project_controller.verify_project_access(project_id, project)

    controller = UserController(db)
    users = await controller.list_project_users(
        project_id,
        skip=skip,
        limit=limit,
        search=search,
        sort_by=sort_by,
        order=order
    )

    # Get project title (all users in this list belong to the same project)
    project_title = project.title if project else None

    return [
        UserResponse(
            ID=user.ID,
            name=user.name,
            project_id=user.project_id,
            project_title=project_title,
            active=user.active,
            data=user.data,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
        for user in users
    ]


@router.put("/projects/{project_id}/users/{user_id}", response_model=UserResponse)
async def update_project_user(
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    user_data: UserUpdate,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Update project user (requires project key).
    """
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = UserController(db)
    # Verify user exists and belongs to project
    user = await controller.get_user(user_id)
    if not user or user.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found in project"
        )

    updated_user = await controller.update_user(
        user_id,
        name=user_data.name,
        password=user_data.password,
        active=user_data.active
    )

    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return UserResponse.model_validate(updated_user)


@router.delete("/projects/{project_id}/users/{user_id}")
async def delete_project_user(
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Remove user from project (requires project key).
    """
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = UserController(db)
    success = await controller.unassign_user_from_project(user_id, project_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found in project"
        )

    return {"message": "User removed from project successfully"}


# User-project relationship management
@router.post("/projects/{project_id}/users/{user_id}")
async def assign_user_to_project(
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    auth_result: tuple = Depends(validate_master_or_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Add user to project (create UserToProject relationship) (requires master key or project key).
    """
    from auth.key_validators import validate_master_or_project_key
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
        project = await project_controller.verify_project_access(project_id, project)

    controller = UserController(db)
    success = await controller.assign_user_to_project(user_id, project_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already in project"
        )

    return {"message": "User assigned to project successfully"}


@router.delete("/projects/{project_id}/users/{user_id}")
async def unassign_user_from_project(
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    auth_result: tuple = Depends(validate_master_or_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Remove user from project (delete UserToProject relationship) (requires master key or project key).
    """
    from auth.key_validators import validate_master_or_project_key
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
        project = await project_controller.verify_project_access(project_id, project)

    controller = UserController(db)
    success = await controller.unassign_user_from_project(user_id, project_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found in project"
        )

    return {"message": "User unassigned from project successfully"}


@router.get("/{user_id}/projects", response_model=List[project.ProjectResponse])
async def get_user_projects(
    user_id: uuid.UUID,
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of projects for a user (requires master key).
    """
    from controllers.auth_controller import AuthController
    
    controller = AuthController(db)
    projects = await controller.get_user_projects(user_id)
    
    # Get owner names for projects with owners
    from repositories.user_repository import UserRepository
    from database.models import User
    user_repo = UserRepository(db)
    
    owner_ids = [p.owner_id for p in projects if p.owner_id]
    owner_lookup = {}
    if owner_ids:
        owner_users = await user_repo.filter(User.ID.in_(owner_ids))
        owner_lookup = {str(user.ID): user.name for user in owner_users}
    
    project_controller = ProjectController(db)
    projects_with_stats = []
    for proj in projects:
        stats = await project_controller.get_project_stats(proj.ID)
        projects_with_stats.append(
            project.ProjectResponse(
                ID=proj.ID,
                title=proj.title,
                secret=proj.secret,
                owner_id=proj.owner_id,
                owner_name=owner_lookup.get(str(proj.owner_id)) if proj.owner_id else None,
                active=proj.active,
                created_at=proj.created_at,
                updated_at=proj.updated_at,
                users_count=stats["users_count"],
                groups_count=stats["groups_count"],
                permissions_count=stats["permissions_count"],
                user_permissions_count=stats["user_permissions_count"]
            )
        )
    
    return projects_with_stats


@router.get("/{user_id}/owned-projects", response_model=List[project.ProjectResponse])
async def get_user_owned_projects(
    user_id: uuid.UUID,
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of projects owned by a user (requires master key).
    """
    from controllers.project_controller import ProjectController
    from repositories.project_repository import ProjectRepository
    from database.models import Project
    
    project_controller = ProjectController(db)
    project_repo = ProjectRepository(db)
    
    # Get projects where owner_id matches user_id
    projects = await project_controller.list_projects(
        skip=0,
        limit=1000,
        owner_id=user_id,
        sort_by="created_at",
        order="desc"
    )
    
    # Get owner names for projects with owners
    from repositories.user_repository import UserRepository
    from database.models import User
    user_repo = UserRepository(db)
    
    owner_ids = [p.owner_id for p in projects if p.owner_id]
    owner_lookup = {}
    if owner_ids:
        owner_users = await user_repo.filter(User.ID.in_(owner_ids))
        owner_lookup = {str(user.ID): user.name for user in owner_users}
    
    projects_with_stats = []
    for proj in projects:
        stats = await project_controller.get_project_stats(proj.ID)
        projects_with_stats.append(
            project.ProjectResponse(
                ID=proj.ID,
                title=proj.title,
                secret=proj.secret,
                owner_id=proj.owner_id,
                owner_name=owner_lookup.get(str(proj.owner_id)) if proj.owner_id else None,
                active=proj.active,
                created_at=proj.created_at,
                updated_at=proj.updated_at,
                users_count=stats["users_count"],
                groups_count=stats["groups_count"],
                permissions_count=stats["permissions_count"],
                user_permissions_count=stats["user_permissions_count"]
            )
        )
    
    return projects_with_stats


@router.get("/{user_id}/permissions", response_model=List[internal.PermissionResponse])
async def get_user_permissions(
    user_id: uuid.UUID,
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of user permissions (requires master key).
    """
    from repositories.user_permissions_repository import UserPermissionsRepository
    from repositories.external_objects_repository import ExternalObjectsRepository
    
    user_permissions_repo = UserPermissionsRepository(db)
    external_objects_repo = ExternalObjectsRepository(db)
    
    # Get all user permissions
    user_perms = await user_permissions_repo.filter(
        UserPermissions.user_id == user_id
    )
    
    # Get external objects for readable names
    entity_ids = [perm.entity_id for perm in user_perms]
    external_objects = []
    if entity_ids:
        from database.models import ExternalObjects
        external_objects = await external_objects_repo.filter(
            ExternalObjects.ID.in_(entity_ids)
        )
    
    entity_lookup = {str(obj.ID): obj.title for obj in external_objects}
    entity_project_lookup = {str(obj.ID): obj.project_id for obj in external_objects}
    
    # Get projects for lookup
    from repositories.project_repository import ProjectRepository
    project_repo = ProjectRepository(db)
    project_ids = list(set([obj.project_id for obj in external_objects]))
    projects = []
    if project_ids:
        from database.models import Project
        projects = await project_repo.filter(Project.ID.in_(project_ids))
    project_lookup = {str(proj.ID): proj.title for proj in projects}
    
    permissions_list = []
    for perm in user_perms:
        project_id = entity_project_lookup.get(str(perm.entity_id))
        permissions_list.append(
            internal.PermissionResponse(
                ID=perm.ID,
                entity_id=perm.entity_id,
                entity_title=entity_lookup.get(str(perm.entity_id)),
                item_id=perm.item_id,
                permissions=perm.permissions,
                user_id=perm.user_id,
                user_name=None,  # We already know it's this user
                group_id=None,
                group_name=None,
                project_id=project_id,
                project_title=project_lookup.get(str(project_id)) if project_id else None,
                created_at=perm.created_at,
                updated_at=perm.updated_at
            )
        )
    
    return permissions_list


@router.get("/{user_id}/groups", response_model=List[internal.GroupResponse])
async def get_user_groups(
    user_id: uuid.UUID,
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of groups for a user (requires master key).
    """
    from repositories.user_group_repository import UserGroupRepository
    
    group_repo = UserGroupRepository(db)
    
    # Get all groups for this user across all projects
    from database.models import UserGroup, UserToUserGroup
    from sqlalchemy import select
    
    query = select(UserGroup).join(
        UserToUserGroup, UserGroup.ID == UserToUserGroup.group_id
    ).filter(UserToUserGroup.user_id == user_id)
    
    result = await db.execute(query)
    groups = list(result.scalars().all())
    
    # Get project titles for groups
    project_ids = [group.project_id for group in groups]
    project_lookup = {}
    if project_ids:
        from repositories.project_repository import ProjectRepository
        project_repo = ProjectRepository(db)
        projects = await project_repo.filter(Project.ID.in_(project_ids))
        project_lookup = {str(proj.ID): proj.title for proj in projects}
    
    # Create response with project titles
    groups_with_titles = []
    for group in groups:
        group_dict = {
            "ID": group.ID,
            "project_id": group.project_id,
            "name": group.name,
            "created_at": group.created_at,
            "updated_at": group.updated_at,
            "project_title": project_lookup.get(str(group.project_id))
        }
        groups_with_titles.append(internal.GroupResponse(**group_dict))
    
    return groups_with_titles

