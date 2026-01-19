"""
Service for checking authentication quotas.
"""
from typing import Optional, Tuple
from uuid import UUID
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from repositories.authorization_request_repository import AuthorizationRequestRepository
from config import get_settings

settings = get_settings()


class QuotaService:
    """Service for quota checking."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.auth_req_repo = AuthorizationRequestRepository(db)
    
    async def check_pending_quota(self) -> Tuple[bool, Optional[str]]:
        """
        Check global pending requests quota.
        
        Returns:
            (is_allowed, error_message)
        """
        count = await self.auth_req_repo.count_pending_global()
        if count >= settings.AUTH_QUOTA_PENDING_MAX:
            return False, "quota reached"
        return True, None
    
    async def check_token_request_quota(self, user_id: UUID) -> Tuple[bool, Optional[str]]:
        """
        Check if user can request new token (time-based quota).
        
        Returns:
            (is_allowed, error_message)
        """
        last_request = await self.auth_req_repo.get_last_token_request(user_id)
        if not last_request:
            return True, None
        
        time_diff = (datetime.utcnow() - last_request.created_at).total_seconds()
        if time_diff < settings.AUTH_QUOTA_TOKEN_REQUEST_SECONDS:
            return False, "quota reached"
        
        return True, None
    
    async def check_tokens_per_hour_quota(self, user_id: UUID) -> Tuple[bool, Optional[str]]:
        """
        Check if user exceeded tokens per hour quota.
        
        Returns:
            (is_allowed, error_message)
        """
        recent_tokens = await self.auth_req_repo.get_recent_tokens_by_user(user_id, hours=1)
        if len(recent_tokens) >= settings.AUTH_QUOTA_TOKENS_PER_HOUR:
            return False, "quota reached"
        return True, None

