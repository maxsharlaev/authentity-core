"""
Service for two-factor authentication.
"""
from typing import Optional, Tuple
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import AuthorizationRequest, TwoFactorStatus
from config import get_settings

settings = get_settings()

# Try to import httpx, use None if not available
try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False
    httpx = None


class TwoFactorService:
    """Service for 2FA operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    def is_enabled(self) -> bool:
        """Check if 2FA is enabled."""
        return settings.AUTH_2FA_ENABLED and bool(settings.AUTH_2FA_URL)
    
    async def initiate_2fa(
        self,
        auth_request: AuthorizationRequest
    ) -> Tuple[bool, Optional[str]]:
        """
        Initiate 2FA verification.
        
        Returns:
            (success, error_message)
        """
        if not self.is_enabled():
            return True, None  # 2FA disabled, skip
        
        if not HTTPX_AVAILABLE:
            return False, "service failed"
        
        if not settings.AUTH_2FA_URL:
            return False, "service failed"
        
        callback_url = settings.AUTH_2FA_CALLBACK_URL or settings.EXTERNAL_AUTH_CALLBACK_URL
        if not callback_url:
            return False, "service failed"
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    settings.AUTH_2FA_URL,
                    json={
                        "verification_id": str(auth_request.verification_id),
                        "username": auth_request.username,
                        "data": auth_request.data,
                        "callback_url": callback_url
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                
                # Update status to processing
                auth_request.status2fa = TwoFactorStatus.PROCESSING
                await self.db.commit()
                
                return True, None
        except httpx.HTTPError:
            return False, "service failed"
        except Exception:
            return False, "service failed"
    
    async def handle_2fa_callback(
        self,
        verification_id: UUID,
        status: str
    ) -> bool:
        """
        Handle 2FA callback.
        
        Returns:
            True if callback processed successfully
        """
        from repositories.authorization_request_repository import AuthorizationRequestRepository
        auth_req_repo = AuthorizationRequestRepository(self.db)
        
        auth_request = await auth_req_repo.get_by_verification_id(verification_id)
        if not auth_request:
            return False
        
        if status == "success":
            auth_request.status2fa = TwoFactorStatus.PASSED
        else:
            auth_request.status2fa = TwoFactorStatus.FAILED
        
        await self.db.commit()
        return True

