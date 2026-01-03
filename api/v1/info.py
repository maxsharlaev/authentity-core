"""
External API v1 - Information endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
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
from typing import List, Dict, Any

router = APIRouter(prefix="/api/v1", tags=["info"])


@router.get("/auth/me/projects", response_model=List[ProjectResponse])
async def get_user_projects(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of user projects.
    """
    user_to_project_repo = UserToProjectRepository(db)
    project_repo = ProjectRepository(db)

    # Get all user-project relationships
    from database.models import UserToProject
    user_to_projects = await user_to_project_repo.filter(UserToProject.user_id == user.ID)

    projects = []
    for user_to_project in user_to_projects:
        project = await project_repo.get_by_id(user_to_project.project_id)
        if project:
            projects.append(ProjectResponse(
                ID=project.ID,
                title=project.title,
                secret=project.secret
            ))

    return projects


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
        secret=project.secret
    )


@router.get("/projects/{project_id}/groups", response_model=List[dict])
async def get_project_groups(
    project_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of project groups (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    from repositories.user_group_repository import UserGroupRepository
    group_repo = UserGroupRepository(db)
    groups = await group_repo.get_by_project_id(project_id)

    return [
        {
            "ID": str(group.ID),
            "project_id": str(group.project_id),
            "name": group.name
        }
        for group in groups
    ]

