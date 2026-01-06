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
    Get current user based on token (optimized with JOIN).

    Raises:
        HTTPException: If user not found
    """
    from sqlalchemy import select
    from database.models import UserToProject, User
    
    # Single query with JOIN instead of 2 separate queries
    result = await db.execute(
        select(User)
        .join(UserToProject, User.ID == UserToProject.user_id)
        .filter(UserToProject.ID == token.user_to_project_id)
    )
    user = result.scalar_one_or_none()
    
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
    Get current project ID based on token (optimized).

    Returns:
        Project UUID
    """
    from sqlalchemy import select
    from database.models import UserToProject
    
    # Direct query for project_id only
    result = await db.execute(
        select(UserToProject.project_id)
        .filter(UserToProject.ID == token.user_to_project_id)
    )
    project_id = result.scalar_one_or_none()

    if not project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User-to-project relationship not found"
        )

    return project_id
