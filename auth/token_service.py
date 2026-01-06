"""
Token authorization service (async version with repositories and Redis caching).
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
from cache import get_cache, set_cache, delete_cache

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

    # Cache token if caching is enabled
    if settings.CACHE_ENABLED:
        cache_key = f"token:{token_value}"
        cache_data = {
            "token": token_value,
            "user_to_project_id": str(token.user_to_project_id),
            "expires_at": token.expires_at.isoformat()
        }
        # Cache until expiration (with some buffer)
        ttl = int((expires_at - datetime.utcnow()).total_seconds())
        if ttl > 0:
            await set_cache(cache_key, cache_data, expire_seconds=min(ttl, settings.CACHE_TOKEN_TTL))

    return token


async def validate_token(db: AsyncSession, token: str) -> Optional[Token]:
    """
    Validate token (with Redis caching).

    Args:
        db: Async database session
        token: Token value

    Returns:
        Token or None if token is invalid
    """
    # Try cache first if enabled
    if settings.CACHE_ENABLED:
        cache_key = f"token:{token}"
        cached_data = await get_cache(cache_key)
        
        if cached_data:
            # Check expiration
            expires_at = datetime.fromisoformat(cached_data["expires_at"])
            if expires_at > datetime.utcnow():
                # Token is valid in cache, fetch from DB (we need full object for relationships)
                # But we skip the is_valid check since cache confirms validity
                token_repo = TokenRepository(db)
                token_obj = await token_repo.get_by_token(token)
                if token_obj and token_obj.expires_at > datetime.utcnow():
                    return token_obj
                # If token not found or expired in DB, remove from cache
                await delete_cache(cache_key)
                return None
            else:
                # Expired, remove from cache
                await delete_cache(cache_key)
                return None

    # Fallback to database (optimized: single query instead of is_valid + get_by_token)
    token_repo = TokenRepository(db)
    token_obj = await token_repo.get_by_token(token)
    
    # Validate token
    if not token_obj or token_obj.expires_at < datetime.utcnow():
        return None
    
    # Cache valid token
    if settings.CACHE_ENABLED and token_obj:
        cache_key = f"token:{token}"
        cache_data = {
            "token": token_obj.token,
            "user_to_project_id": str(token_obj.user_to_project_id),
            "expires_at": token_obj.expires_at.isoformat()
        }
        ttl = int((token_obj.expires_at - datetime.utcnow()).total_seconds())
        if ttl > 0:
            await set_cache(cache_key, cache_data, expire_seconds=min(ttl, settings.CACHE_TOKEN_TTL))
    
    return token_obj


async def revoke_token(db: AsyncSession, token: str) -> bool:
    """
    Revoke (delete) token (with cache invalidation).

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

    # Delete token from database
    await token_repo.delete(token_obj.ID)
    
    # Invalidate cache
    if settings.CACHE_ENABLED:
        cache_key = f"token:{token}"
        await delete_cache(cache_key)
    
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

    # Get tokens before deletion (for cache invalidation)
    tokens = await token_repo.get_by_user_to_project_id(user_to_project.ID)
    count = len(tokens)
    
    if count == 0:
        return 0

    # Optimized: bulk delete instead of N individual deletes
    from database.models import Token
    from sqlalchemy import delete
    
    await db.execute(
        delete(Token).filter(Token.user_to_project_id == user_to_project.ID)
    )
    await db.commit()
    
    # Invalidate cache for all deleted tokens
    if settings.CACHE_ENABLED:
        for token in tokens:
            cache_key = f"token:{token.token}"
            await delete_cache(cache_key)
    
    return count
