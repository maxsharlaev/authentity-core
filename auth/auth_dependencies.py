"""
Authorization dependencies for FastAPI (async version with repositories).
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import uuid

from database.session import get_db
from database.models import Token, User
from repositories.token_repository import TokenRepository
from repositories.user_to_project_repository import UserToProjectRepository
from repositories.user_repository import UserRepository
from auth.token_service import validate_token

security = HTTPBearer()


async def get_current_token(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> Token:
    """
    Get current valid token from Authorization header.

    Raises:
        HTTPException: If token is invalid or missing
    """
    token_value = credentials.credentials
    token = await validate_token(db, token_value)

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return token


async def get_current_user(
    token: Token = Depends(get_current_token),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Get current user based on token.

    Raises:
        HTTPException: If user not found
    """
    user_to_project_repo = UserToProjectRepository(db)
    user_repo = UserRepository(db)

    user_to_project = await user_to_project_repo.get_by_id(token.user_to_project_id)
    if not user_to_project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User-to-project relationship not found"
        )

    user = await user_repo.get_by_id(user_to_project.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user


async def get_current_project_id(
    token: Token = Depends(get_current_token),
    db: AsyncSession = Depends(get_db)
) -> uuid.UUID:
    """
    Get current project ID based on token.

    Returns:
        Project UUID
    """
    user_to_project_repo = UserToProjectRepository(db)
    user_to_project = await user_to_project_repo.get_by_id(token.user_to_project_id)

    if not user_to_project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User-to-project relationship not found"
        )

    return user_to_project.project_id
