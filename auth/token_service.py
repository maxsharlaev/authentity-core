"""
Token authorization service (async version with repositories).
"""
import secrets
import uuid
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import Token
from repositories.token_repository import TokenRepository
from repositories.user_to_project_repository import UserToProjectRepository
from config import get_settings

settings = get_settings()


def generate_token() -> str:
    """
    Generate random token for authorization.
    """
    return secrets.token_urlsafe(64)


async def create_token(db: AsyncSession, user_id: uuid.UUID, project_id: uuid.UUID) -> Token:
    """
    Create new token for user in project.

    Args:
        db: Async database session
        user_id: User ID
        project_id: Project ID

    Returns:
        Token: Created token
    """
    # Create repositories
    user_to_project_repo = UserToProjectRepository(db)
    token_repo = TokenRepository(db)

    # Get or create user_to_project relationship
    user_to_project = await user_to_project_repo.get_or_create(user_id, project_id)

    # Generate token
    token_value = generate_token()
    expires_at = datetime.utcnow() + timedelta(hours=settings.TOKEN_EXPIRE_HOURS)

    # Create token record
    token = await token_repo.create(
        token=token_value,
        user_to_project_id=user_to_project.ID,
        expires_at=expires_at
    )

    return token


async def validate_token(db: AsyncSession, token: str) -> Optional[Token]:
    """
    Validate token.

    Args:
        db: Async database session
        token: Token value

    Returns:
        Token or None if token is invalid
    """
    token_repo = TokenRepository(db)

    # Validate through repository
    if not await token_repo.is_valid(token):
        return None

    # Get token
    token_obj = await token_repo.get_by_token(token)
    return token_obj


async def revoke_token(db: AsyncSession, token: str) -> bool:
    """
    Revoke (delete) token.

    Args:
        db: Async database session
        token: Token value

    Returns:
        True if token was deleted, False if not found
    """
    token_repo = TokenRepository(db)
    token_obj = await token_repo.get_by_token(token)

    if not token_obj:
        return False

    # Delete token
    await token_repo.delete(token_obj.ID)
    return True


async def revoke_all_user_project_tokens(db: AsyncSession, user_id: uuid.UUID, project_id: uuid.UUID) -> int:
    """
    Revoke all user tokens in project.

    Args:
        db: Async database session
        user_id: User ID
        project_id: Project ID

    Returns:
        Number of deleted tokens
    """
    user_to_project_repo = UserToProjectRepository(db)
    token_repo = TokenRepository(db)

    user_to_project = await user_to_project_repo.get_by_user_and_project(user_id, project_id)
    if not user_to_project:
        return 0

    tokens = await token_repo.get_by_user_to_project_id(user_to_project.ID)

    count = 0
    for token in tokens:
        await token_repo.delete(token.ID)
        count += 1

    return count
