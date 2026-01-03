"""
Internal API - User management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from database.session import get_db
from database.models import User, Project
from auth.key_validators import validate_master_key, validate_project_key, validate_master_or_project_key
from controllers.user_controller import UserController
from controllers.project_controller import ProjectController
from schemas.auth import UserCreate, UserResponse
import uuid

router = APIRouter(prefix="/api/internal/users", tags=["internal-users"])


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

    return UserResponse(
        ID=user.ID,
        name=user.name
    )


@router.get("", response_model=List[UserResponse])
async def list_users(
    _: bool = Depends(validate_master_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of all users (requires master key).
    """
    controller = UserController(db)
    users = await controller.list_users()

    return [
        UserResponse(
            ID=user.ID,
            name=user.name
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

    return UserResponse(
        ID=user.ID,
        name=user.name
    )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: uuid.UUID,
    user_data: UserCreate,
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
        password=user_data.password
    )

    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return UserResponse(
        ID=updated_user.ID,
        name=updated_user.name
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

    return UserResponse(
        ID=user.ID,
        name=user.name
    )


@router.get("/projects/{project_id}/users", response_model=List[UserResponse])
async def list_project_users(
    project_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of project users (requires project key).
    """
    project_controller = ProjectController(db)
    project = await project_controller.verify_project_access(project_id, project)

    controller = UserController(db)
    users = await controller.list_project_users(project_id)

    return [
        UserResponse(
            ID=user.ID,
            name=user.name
        )
        for user in users
    ]


@router.put("/projects/{project_id}/users/{user_id}", response_model=UserResponse)
async def update_project_user(
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    user_data: UserCreate,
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
        password=user_data.password
    )

    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return UserResponse(
        ID=updated_user.ID,
        name=updated_user.name
    )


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

