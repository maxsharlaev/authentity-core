"""
External API v1 - User management endpoints (project key).
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from database.session import get_db
from database.models import User, Project
from auth.key_validators import validate_project_key
from controllers.user_controller import UserController
from controllers.project_controller import ProjectController
from schemas.auth import UserCreate, UserUpdate, UserResponse
import uuid

router = APIRouter(prefix="/api/v1/projects/{project_id}/users", tags=["v1-users"])


@router.post("", response_model=UserResponse)
async def create_user(
    project_id: uuid.UUID,
    user_data: UserCreate,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Register new user in project (requires project key).
    """
    # Verify project key matches project_id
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

    return UserResponse(
        ID=user.ID,
        name=user.name,
        project_id=user.project_id,
        project_title=project.title,
        active=user.active,
        data=user.data,
        created_at=user.created_at,
        updated_at=user.updated_at
    )


@router.get("", response_model=List[UserResponse])
async def list_users(
    project_id: uuid.UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by name"),
    sort_by: Optional[str] = Query(None, description="Sort by field (name, ID)"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Sort order"),
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of project users with pagination, search and sorting (requires project key).
    
    Query parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Maximum number of records (default: 100, max: 1000)
    - search: Search string for name (optional)
    - sort_by: Field to sort by - name, ID (optional, default: ID)
    - order: Sort order - asc, desc (default: asc)
    """
    # Verify project key matches project_id
    project_controller = ProjectController(db)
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

    return [
        UserResponse(
            ID=user.ID,
            name=user.name,
            project_id=user.project_id,
            project_title=project.title,
            active=user.active,
            data=user.data,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
        for user in users
    ]


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user details (requires project key).
    """
    # Verify project key matches project_id
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = UserController(db)
    user = await controller.get_user(user_id)
    
    if not user or user.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found in project"
        )

    return UserResponse(
        ID=user.ID,
        name=user.name,
        project_id=user.project_id,
        project_title=project.title,
        active=user.active,
        data=user.data,
        created_at=user.created_at,
        updated_at=user.updated_at
    )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    user_data: UserUpdate,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Update user (requires project key).
    """
    # Verify project key matches project_id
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

    update_data = {}
    if user_data.name is not None:
        update_data["name"] = user_data.name
    if user_data.password is not None:
        update_data["password"] = user_data.password
    if user_data.active is not None:
        update_data["active"] = user_data.active
    if user_data.data is not None:
        update_data["data"] = user_data.data

    updated_user = await controller.update_user(user_id, **update_data)

    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return UserResponse(
        ID=updated_user.ID,
        name=updated_user.name,
        project_id=updated_user.project_id,
        project_title=project.title,
        active=updated_user.active,
        data=updated_user.data,
        created_at=updated_user.created_at,
        updated_at=updated_user.updated_at
    )


@router.delete("/{user_id}")
async def delete_user(
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete user from project (requires project key).
    """
    # Verify project key matches project_id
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

    success = await controller.delete_user(user_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return {"message": "User deleted successfully"}


