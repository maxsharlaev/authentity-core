"""
Service for handling different authentication providers.
"""
from typing import Optional, Dict, Any, Tuple
from uuid import UUID
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import User, Project, AuthorizationRequest, AuthProviderType, AuthStatus, TwoFactorStatus
from repositories.user_repository import UserRepository
from repositories.project_repository import ProjectRepository
from auth.password_service import verify_password
from auth.token_service import create_token
from config import get_settings

settings = get_settings()

# Try to import httpx, use None if not available
try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False
    httpx = None


class AuthProviderService:
    """Service for authentication providers."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = UserRepository(db)
        self.project_repo = ProjectRepository(db)
    
    async def authenticate_password(
        self,
        username: str,
        password: str,
        project_id: UUID,
        auth_request: AuthorizationRequest
    ) -> Tuple[Optional[User], Optional[str]]:
        """
        Authenticate using password provider.
        
        Returns:
            (user, error_message)
        """
        user = await self.user_repo.get_by_name(username)
        if not user:
            return None, "wrong credentials"
        
        if not user.active:
            return None, "wrong credentials"
        
        if not verify_password(password, user.password):
            return None, "wrong credentials"
        
        # Check if user belongs to project
        from repositories.user_to_project_repository import UserToProjectRepository
        user_to_project_repo = UserToProjectRepository(self.db)
        user_to_project = await user_to_project_repo.get_by_user_and_project(user.ID, project_id)
        if not user_to_project:
            return None, "wrong credentials"
        
        return user, None
    
    async def authenticate_oauth(
        self,
        provider_name: str,
        auth_code: str,
        project_id: UUID,
        auth_request: AuthorizationRequest
    ) -> Tuple[Optional[User], Optional[str]]:
        """
        Authenticate using OAuth provider (Authorization Code flow).
        
        Returns:
            (user, error_message)
        """
        if not HTTPX_AVAILABLE:
            return None, "service failed"
        
        # Get project OAuth credentials
        project = await self.project_repo.get_by_id(project_id)
        if not project or not project.data:
            return None, "service failed"
        
        oauth_config = project.data.get("oauth", {}).get(provider_name)
        if not oauth_config:
            return None, "service failed"
        
        client_id = oauth_config.get("client_id")
        client_secret = oauth_config.get("client_secret")
        token_url = oauth_config.get("token_url")
        userinfo_url = oauth_config.get("userinfo_url")
        
        if not all([client_id, client_secret, token_url]):
            return None, "service failed"
        
        # Exchange code for token
        try:
            async with httpx.AsyncClient() as client:
                token_response = await client.post(
                    token_url,
                    data={
                        "code": auth_code,
                        "client_id": client_id,
                        "client_secret": client_secret,
                        "grant_type": "authorization_code",
                        "redirect_uri": oauth_config.get("redirect_uri")
                    },
                    timeout=10.0
                )
                token_response.raise_for_status()
                token_data = token_response.json()
                access_token = token_data.get("access_token")
                
                if not access_token:
                    return None, "service failed"
                
                # Get user info
                if userinfo_url:
                    userinfo_response = await client.get(
                        userinfo_url,
                        headers={"Authorization": f"Bearer {access_token}"},
                        timeout=10.0
                    )
                    userinfo_response.raise_for_status()
                    userinfo = userinfo_response.json()
                else:
                    # Some providers return user info in token response
                    userinfo = token_data
                
                # Map OAuth user to our user (depends on provider)
                oauth_username = self._extract_username_from_oauth(userinfo, provider_name)
                
                # Find or create user
                user = await self.user_repo.get_by_name(oauth_username)
                if not user:
                    return None, "wrong credentials"  # User must exist
                
                if not user.active:
                    return None, "wrong credentials"
                
                # Check if user belongs to project
                from repositories.user_to_project_repository import UserToProjectRepository
                user_to_project_repo = UserToProjectRepository(self.db)
                user_to_project = await user_to_project_repo.get_by_user_and_project(user.ID, project_id)
                if not user_to_project:
                    return None, "wrong credentials"
                
                return user, None
                
        except httpx.HTTPError:
            return None, "service failed"
        except Exception:
            return None, "service failed"
    
    def _extract_username_from_oauth(self, userinfo: Dict[str, Any], provider: str) -> str:
        """Extract username from OAuth userinfo (provider-specific)."""
        if provider == "google":
            email = userinfo.get("email", "")
            if email:
                return email.split("@")[0]  # Or use sub/email
            return userinfo.get("sub", "")
        elif provider == "github":
            return userinfo.get("login", "") or userinfo.get("username", "")
        # Add other providers as needed
        return userinfo.get("username") or userinfo.get("email", "").split("@")[0] if userinfo.get("email") else ""
    
    async def initiate_external(
        self,
        username: str,
        data: Optional[str],
        project_id: UUID,
        auth_request: AuthorizationRequest
    ) -> Tuple[bool, Optional[str]]:
        """
        Initiate external authentication.
        
        Returns:
            (success, error_message)
        """
        if not HTTPX_AVAILABLE:
            return False, "service failed"
        
        if not settings.EXTERNAL_AUTH_URL:
            return False, "service failed"
        
        callback_url = settings.EXTERNAL_AUTH_CALLBACK_URL
        if not callback_url:
            return False, "service failed"
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    settings.EXTERNAL_AUTH_URL,
                    json={
                        "verification_id": str(auth_request.verification_id),
                        "username": username,
                        "data": data,
                        "callback_url": callback_url
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                return True, None
        except httpx.HTTPError:
            return False, "service failed"
        except Exception:
            return False, "service failed"

