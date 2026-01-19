"""
External API v1 - Information endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from database.session import get_db
from database.models import User, Token, Project
from repositories.user_repository import UserRepository
from repositories.user_to_project_repository import UserToProjectRepository
from repositories.project_repository import ProjectRepository
from auth.auth_dependencies import get_current_user, get_current_token
from auth.key_validators import validate_project_key
from schemas.project import ProjectResponse
from schemas.auth import UserResponse
import uuid
from typing import List, Dict, Any, Optional

router = APIRouter(prefix="/api/v1", tags=["info"])


@router.get("/auth/me/projects", response_model=List[ProjectResponse])
async def get_user_projects(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of user projects (optimized with JOIN).
    """
    from database.models import UserToProject
    from sqlalchemy import select

    # Single query with JOIN instead of N+1
    # Only return active projects
    query = select(Project).join(
        UserToProject, Project.ID == UserToProject.project_id
    ).filter(
        UserToProject.user_id == user.ID,
        Project.active == True
    )
    
    result = await db.execute(query)
    projects_list = result.scalars().all()

    return [
        ProjectResponse(
            ID=project.ID,
            title=project.title,
            secret=project.secret,
            active=project.active
        )
        for project in projects_list
    ]


@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project_info(
    project_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get project information (requires project key).
    """
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    return ProjectResponse(
        ID=project.ID,
        title=project.title,
        secret=project.secret,
        active=project.active
    )


@router.get("/projects/{project_id}/groups", response_model=List[dict])
async def get_project_groups(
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
    Get list of project groups with pagination, search and sorting (requires project key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - search: Search string for name (optional)
    - active: Filter by active status (optional)
    - sort_by: Field to sort by - name, created_at, ID (optional, default: created_at)
    - order: Sort order - asc, desc (default: asc)
    """
    # Verify project key matches project_id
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

    return [
        {
            "ID": str(group.ID),
            "project_id": str(group.project_id),
            "name": group.name,
            "active": group.active,
            "created_at": group.created_at.isoformat() if group.created_at else None,
            "updated_at": group.updated_at.isoformat() if group.updated_at else None
        }
        for group in groups
    ]

