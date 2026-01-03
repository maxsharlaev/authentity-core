"""
Internal API - Project management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from database.session import get_db
from database.models import Project
from auth.key_validators import validate_master_key, validate_project_key, validate_master_or_project_key
from controllers.project_controller import ProjectController
from schemas.project import ProjectCreate, ProjectResponse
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
    project = await controller.create_project(title=project_data.title)

    return ProjectResponse(
        ID=project.ID,
        title=project.title,
        secret=project.secret
    )


@router.get("", response_model=List[ProjectResponse])
async def list_projects(
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of all projects (requires master key).
    """
    controller = ProjectController(db)
    projects = await controller.list_projects()

    return [
        ProjectResponse(
            ID=project.ID,
            title=project.title,
            secret=project.secret
        )
        for project in projects
    ]


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get project information (requires master key or project key).
    """
    # If project key was used, verify it matches
    if project.ID != project_id:
        # Try to get project by ID if master key was used
        project_repo = ProjectRepository(db)
        project = await project_repo.get_by_id(project_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

    return ProjectResponse(
        ID=project.ID,
        title=project.title,
        secret=project.secret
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

    updated_project = await controller.update_project(project_id, title=project_data.title)

    if not updated_project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    return ProjectResponse(
        ID=updated_project.ID,
        title=updated_project.title,
        secret=updated_project.secret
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

    return ProjectResponse(
        ID=updated_project.ID,
        title=updated_project.title,
        secret=updated_project.secret
    )

