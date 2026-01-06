"""
External API v1 - Authentication endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from database.session import get_db
from database.models import User, Token
from controllers.auth_controller import AuthController
from auth.auth_dependencies import get_current_user, get_current_token
from schemas.auth import LoginRequest, TokenResponse, UserResponse
import uuid

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Get user key (login).

    Requires:
    - Username
    - Password
    - Project secret key
    """
    controller = AuthController(db)
    token = await controller.login(login_data.username, login_data.password, login_data.project_secret)

    return TokenResponse(
        token=token.token,
        expires_at=token.expires_at
    )


@router.post("/logout")
async def logout(
    token_obj: Token = Depends(get_current_token),
    db: AsyncSession = Depends(get_db)
):
    """
    Revoke user key (logout).
    """
    controller = AuthController(db)
    await controller.logout(token_obj.token)

    return {"message": "Token revoked successfully"}


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get current user information.
    """
    # Get project info if user belongs to a project
    project_title = None
    if user.project_id:
        from repositories.project_repository import ProjectRepository
        project_repo = ProjectRepository(db)
        project = await project_repo.get_by_id(user.project_id)
        if project:
            project_title = project.title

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

