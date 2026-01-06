"""
Internal API - Project management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from database.session import get_db
from database.models import Project
from auth.key_validators import validate_master_key, validate_project_key, validate_master_or_project_key
from controllers.project_controller import ProjectController
from schemas.project import ProjectCreate, ProjectResponse, PaginatedProjectResponse
import uuid

router = APIRouter(prefix="/api/internal/projects", tags=["internal-projects"])


@router.post("", response_model=ProjectResponse)
async def create_project(
    project_data: ProjectCreate,
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Create new project (requires master key).
    """
    controller = ProjectController(db)
    project = await controller.create_project(
        title=project_data.title,
        owner_id=project_data.owner_id,
        active=project_data.active if project_data.active is not None else True
    )

    # Get project statistics
    stats = await controller.get_project_stats(project.ID)
    
    # Get owner name if owner_id exists
    owner_name = None
    if project.owner_id:
        from repositories.user_repository import UserRepository
        from database.models import User
        user_repo = UserRepository(db)
        owner = await user_repo.get_by_id(project.owner_id)
        owner_name = owner.name if owner else None
    
    return ProjectResponse(
        ID=project.ID,
        title=project.title,
        secret=project.secret,
        owner_id=project.owner_id,
        owner_name=owner_name,
        active=project.active,
        created_at=project.created_at,
        updated_at=project.updated_at,
        users_count=stats["users_count"],
        groups_count=stats["groups_count"],
        permissions_count=stats["permissions_count"],
        user_permissions_count=stats["user_permissions_count"]
    )


@router.get("", response_model=PaginatedProjectResponse)
async def list_projects(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by title"),
    owner_id: Optional[str] = Query(None, description="Filter by owner_id (UUID or 'null' for system projects)"),
    sort_by: Optional[str] = Query(None, description="Sort by field (title, owner, created_at, ID)"),
    order: str = Query("asc", regex="^(asc|desc)$", description="Sort order"),
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of all projects with pagination, search and sorting (requires master key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - search: Search string for title (optional)
    - sort_by: Field to sort by - title, ID (optional, default: ID)
    - order: Sort order - asc, desc (default: asc)
    """
    controller = ProjectController(db)
    
    # Parse owner_id: 'null' means system projects (no owner), otherwise parse as UUID
    filter_owner_id = None
    filter_system_projects = False
    if owner_id is not None:
        if owner_id.lower() == 'null':
            filter_system_projects = True
        else:
            try:
                filter_owner_id = uuid.UUID(owner_id)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid owner_id format"
                )
    
    # Get total count for pagination
    from repositories.project_repository import ProjectRepository
    from database.models import Project
    repo = ProjectRepository(db)
    
    # Build count query with same filters as search and owner_id
    count_conditions = []
    if search:
        count_conditions.append(Project.title.ilike(f"%{search}%"))
    if filter_system_projects:
        count_conditions.append(Project.owner_id.is_(None))
    elif filter_owner_id is not None:
        count_conditions.append(Project.owner_id == filter_owner_id)
    
    total = await repo.count(*count_conditions) if count_conditions else await repo.count()
    
    projects = await controller.list_projects(
        skip=skip,
        limit=limit,
        search=search,
        owner_id=filter_owner_id,
        filter_system_projects=filter_system_projects,
        sort_by=sort_by,
        order=order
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
    
    # Get stats for each project
    projects_with_stats = []
    for project in projects:
        stats = await controller.get_project_stats(project.ID)
        projects_with_stats.append(
            ProjectResponse(
                ID=project.ID,
                title=project.title,
                secret=project.secret,
                owner_id=project.owner_id,
                owner_name=owner_lookup.get(str(project.owner_id)) if project.owner_id else None,
                active=project.active,
                created_at=project.created_at,
                updated_at=project.updated_at,
                users_count=stats["users_count"],
                groups_count=stats["groups_count"],
                permissions_count=stats["permissions_count"],
                user_permissions_count=stats["user_permissions_count"]
            )
        )

    page = (skip // limit) + 1 if limit > 0 else 1
    total_pages = (total + limit - 1) // limit if limit > 0 else 1
    
    return PaginatedProjectResponse(
        items=projects_with_stats,
        total=total,
        page=page,
        limit=limit,
        totalPages=total_pages
    )


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: uuid.UUID,
    auth_result: tuple = Depends(validate_master_or_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get project information (requires master key or project key).
    """
    controller = ProjectController(db)
    master_key_valid, project = auth_result
    
    # If master key was used, get project by ID
    if master_key_valid:
        project = await controller.get_project(project_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
    # If project key was used, verify it matches project_id
    elif project:
        if project.ID != project_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Project ID mismatch"
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication"
        )

    # Get project statistics
    stats = await controller.get_project_stats(project.ID)
    
    # Get owner name if owner_id exists
    owner_name = None
    if project.owner_id:
        from repositories.user_repository import UserRepository
        from database.models import User
        user_repo = UserRepository(db)
        owner = await user_repo.get_by_id(project.owner_id)
        owner_name = owner.name if owner else None
    
    return ProjectResponse(
        ID=project.ID,
        title=project.title,
        secret=project.secret,
        owner_id=project.owner_id,
        owner_name=owner_name,
        active=project.active,
        created_at=project.created_at,
        updated_at=project.updated_at,
        users_count=stats["users_count"],
        groups_count=stats["groups_count"],
        permissions_count=stats["permissions_count"],
        user_permissions_count=stats["user_permissions_count"]
    )


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: uuid.UUID,
    project_data: ProjectCreate,
    auth_result: tuple = Depends(validate_master_or_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Update project (requires master key or project key).
    """
    controller = ProjectController(db)
    master_key_valid, project = auth_result

    if master_key_valid:
        # Master key was used - get project by ID
        project = await controller.get_project(project_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
    else:
        # Project key was used - verify it matches
        project = await controller.verify_project_access(project_id, project)

    updated_project = await controller.update_project(
        project_id,
        title=project_data.title,
        active=project_data.active if project_data.active is not None else None
    )

    if not updated_project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # Get project statistics
    stats = await controller.get_project_stats(updated_project.ID)
    
    # Get owner name if owner_id exists
    owner_name = None
    if updated_project.owner_id:
        from repositories.user_repository import UserRepository
        from database.models import User
        user_repo = UserRepository(db)
        owner = await user_repo.get_by_id(updated_project.owner_id)
        owner_name = owner.name if owner else None
    
    return ProjectResponse(
        ID=updated_project.ID,
        title=updated_project.title,
        secret=updated_project.secret,
        owner_id=updated_project.owner_id,
        owner_name=owner_name,
        created_at=updated_project.created_at,
        updated_at=updated_project.updated_at,
        users_count=stats["users_count"],
        groups_count=stats["groups_count"],
        permissions_count=stats["permissions_count"],
        user_permissions_count=stats["user_permissions_count"]
    )


@router.delete("/{project_id}")
async def delete_project(
    project_id: uuid.UUID,
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete project (requires master key).
    """
    controller = ProjectController(db)
    success = await controller.delete_project(project_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    return {"message": "Project deleted successfully"}


@router.post("/{project_id}/rotate", response_model=ProjectResponse)
async def rotate_project_secret(
    project_id: uuid.UUID,
    auth_result: tuple = Depends(validate_master_or_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Rotate project secret (requires master key or project key).
    """
    controller = ProjectController(db)
    master_key_valid, project = auth_result

    if master_key_valid:
        # Master key was used - get project by ID
        project = await controller.get_project(project_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
    else:
        # Project key was used - verify it matches
        project = await controller.verify_project_access(project_id, project)

    updated_project = await controller.rotate_project_secret(project_id)

    if not updated_project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # Get project statistics
    stats = await controller.get_project_stats(updated_project.ID)
    
    # Get owner name if owner_id exists
    owner_name = None
    if updated_project.owner_id:
        from repositories.user_repository import UserRepository
        from database.models import User
        user_repo = UserRepository(db)
        owner = await user_repo.get_by_id(updated_project.owner_id)
        owner_name = owner.name if owner else None
    
    return ProjectResponse(
        ID=updated_project.ID,
        title=updated_project.title,
        secret=updated_project.secret,
        owner_id=updated_project.owner_id,
        owner_name=owner_name,
        created_at=updated_project.created_at,
        updated_at=updated_project.updated_at,
        users_count=stats["users_count"],
        groups_count=stats["groups_count"],
        permissions_count=stats["permissions_count"],
        user_permissions_count=stats["user_permissions_count"]
    )


# Project users endpoint (for compatibility with frontend)
@router.get("/{project_id}/users", response_model=List[Dict[str, Any]])
async def get_project_users(
    project_id: uuid.UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by name"),
    sort_by: Optional[str] = Query(None, description="Sort by field (name, ID)"),
    order: str = Query("asc", regex="^(asc|desc)$", description="Sort order"),
    auth_result: tuple = Depends(validate_master_or_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of project users with pagination, search and sorting (requires master key or project key).
    """
    from controllers.user_controller import UserController
    
    controller = ProjectController(db)
    master_key_valid, project = auth_result
    
    if master_key_valid:
        # Master key was used - get project by ID
        project = await controller.get_project(project_id)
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
    
    user_controller = UserController(db)
    users = await user_controller.list_project_users(
        project_id,
        skip=skip,
        limit=limit,
        search=search,
        sort_by=sort_by,
        order=order
    )
    
    return [
        {
            "ID": str(user.ID),
            "name": user.name,
            "project_id": str(user.project_id) if user.project_id else None,
            "is_zero_user": user.project_id is None,
            "active": user.active,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "updated_at": user.updated_at.isoformat() if user.updated_at else None
        }
        for user in users
    ]

