"""
Repository for authorization request operations.
"""
from typing import Optional, List
from uuid import UUID
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from database.models import AuthorizationRequest, AuthStatus, AuthProviderType
from repositories.base import BaseRepository


class AuthorizationRequestRepository(BaseRepository[AuthorizationRequest]):
    """Repository for authorization request operations."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(AuthorizationRequest, session)
    
    async def get_by_verification_id(self, verification_id: UUID) -> Optional[AuthorizationRequest]:
        """Get request by verification_id."""
        return await self.first(AuthorizationRequest.verification_id == verification_id)
    
    async def get_pending_by_user(self, user_id: UUID) -> List[AuthorizationRequest]:
        """Get all pending requests for user."""
        return await self.filter(
            and_(
                AuthorizationRequest.user_id == user_id,
                AuthorizationRequest.status == AuthStatus.PENDING
            )
        )
    
    async def count_pending_global(self) -> int:
        """Count global pending requests."""
        return await self.count(
            AuthorizationRequest.status == AuthStatus.PENDING
        )
    
    async def get_recent_tokens_by_user(self, user_id: UUID, hours: int = 1) -> List[AuthorizationRequest]:
        """Get successful auth requests (tokens) for user in last N hours."""
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return await self.filter(
            and_(
                AuthorizationRequest.user_id == user_id,
                AuthorizationRequest.status == AuthStatus.SUCCESS,
                AuthorizationRequest.created_at >= cutoff
            )
        )
    
    async def get_last_token_request(self, user_id: UUID) -> Optional[AuthorizationRequest]:
        """Get last token request (success or failed) for user."""
        result = await self.session.execute(
            select(AuthorizationRequest)
            .filter(
                and_(
                    AuthorizationRequest.user_id == user_id,
                    AuthorizationRequest.status.in_([AuthStatus.SUCCESS, AuthStatus.FAILED])
                )
            )
            .order_by(AuthorizationRequest.created_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()
    
    async def delete_expired(self) -> int:
        """Delete expired requests."""
        from sqlalchemy import delete
        result = await self.session.execute(
            delete(AuthorizationRequest).filter(
                AuthorizationRequest.expires_at < datetime.utcnow()
            )
        )
        count = result.rowcount
        if count > 0:
            await self.session.commit()
        return count
    
    async def invalidate_expired_pending(self) -> int:
        """Mark expired pending requests as expired."""
        from sqlalchemy import update
        result = await self.session.execute(
            update(AuthorizationRequest)
            .filter(
                and_(
                    AuthorizationRequest.status == AuthStatus.PENDING,
                    AuthorizationRequest.expires_at < datetime.utcnow()
                )
            )
            .values(status=AuthStatus.EXPIRED)
        )
        count = result.rowcount
        if count > 0:
            await self.session.commit()
        return count

