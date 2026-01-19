"""
Controller for authentication operations.
"""
from typing import List, Optional, Dict
from uuid import UUID
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status, Request

from database.models import (
    User, Token, Project, AuthorizationRequest,
    AuthProviderType, AuthStatus, TwoFactorStatus
)
from repositories.user_repository import UserRepository
from repositories.project_repository import ProjectRepository
from repositories.authorization_request_repository import AuthorizationRequestRepository
from auth.token_service import create_token, revoke_token
from auth.password_service import verify_password
from services.quota_service import QuotaService
from services.auth_provider_service import AuthProviderService
from services.two_factor_service import TwoFactorService
from controllers.base_controller import BaseController
from config import get_settings
import uuid as uuid_lib

settings = get_settings()


class AuthController(BaseController):
    """Controller for authentication operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(session)
        self.user_repo = UserRepository(session)
        self.project_repo = ProjectRepository(session)
        self.auth_req_repo = AuthorizationRequestRepository(session)
        self.quota_service = QuotaService(session)
        self.auth_provider = AuthProviderService(session)
        self.two_factor = TwoFactorService(session)
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP from request."""
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip.strip()
        return request.client.host if request.client else "unknown"
    
    async def authenticate(
        self,
        username: str,
        password: Optional[str],
        project_secret: UUID,
        provider: str,
        provider_name: Optional[str],
        auth_code: Optional[str],
        data: Optional[str],
        request: Request
    ) -> Dict:
        """
        Universal authentication method.
        
        Returns:
            Dict with status, token/verification_id, message
        """
        # Get project
        project = await self.project_repo.get_by_secret(project_secret)
        if not project or not project.active:
            return {
                "status": "failed",
                "message": "wrong credentials"
            }
        
        # Check pending quota
        allowed, error = await self.quota_service.check_pending_quota()
        if not allowed:
            return {
                "status": "failed",
                "message": error
            }
        
        # Create authorization request
        verification_id = uuid_lib.uuid4()
        expires_at = datetime.utcnow() + timedelta(seconds=settings.AUTH_VERIFICATION_TTL)
        
        try:
            provider_type = AuthProviderType(provider)
        except ValueError:
            return {
                "status": "failed",
                "message": "wrong credentials"
            }
        
        auth_request = await self.auth_req_repo.create(
            verification_id=verification_id,
            username=username,
            project_id=project.ID,
            provider_type=provider_type,
            provider_name=provider_name,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            data=data,
            ip_address=self._get_client_ip(request),
            expires_at=expires_at
        )
        
        # Authenticate based on provider
        user = None
        error_message = None
        
        if provider_type == AuthProviderType.PASSWORD:
            if not password:
                return {"status": "failed", "message": "wrong credentials"}
            user, error_message = await self.auth_provider.authenticate_password(
                username, password, project.ID, auth_request
            )
        
        elif provider_type == AuthProviderType.OAUTH:
            if not auth_code:
                return {"status": "failed", "message": "wrong credentials"}
            user, error_message = await self.auth_provider.authenticate_oauth(
                provider_name or settings.AUTH_OAUTH_DEFAULT_PROVIDER,
                auth_code,
                project.ID,
                auth_request
            )
        
        elif provider_type == AuthProviderType.EXTERNAL:
            success, error_message = await self.auth_provider.initiate_external(
                username, data, project.ID, auth_request
            )
            if not success:
                auth_request.status = AuthStatus.FAILED
                await self.session.commit()
                return {"status": "failed", "message": error_message}
            # External auth is async, return pending
            return {
                "status": "pending",
                "verification_id": verification_id
            }
        
        # Handle authentication result
        if not user or error_message:
            auth_request.status = AuthStatus.FAILED
            await self.session.commit()
            return {"status": "failed", "message": error_message or "wrong credentials"}
        
        # Check token quotas for user
        allowed, error = await self.quota_service.check_token_request_quota(user.ID)
        if not allowed:
            auth_request.status = AuthStatus.FAILED
            await self.session.commit()
            return {"status": "failed", "message": error}
        
        allowed, error = await self.quota_service.check_tokens_per_hour_quota(user.ID)
        if not allowed:
            auth_request.status = AuthStatus.FAILED
            await self.session.commit()
            return {"status": "failed", "message": error}
        
        # Update auth request with user
        auth_request.user_id = user.ID
        
        # Check 2FA
        if self.two_factor.is_enabled():
            success, error = await self.two_factor.initiate_2fa(auth_request)
            if not success:
                auth_request.status = AuthStatus.FAILED
                await self.session.commit()
                return {"status": "failed", "message": error}
            
            # If 2FA is processing, return pending
            if auth_request.status2fa == TwoFactorStatus.PROCESSING:
                await self.session.commit()
                return {
                    "status": "pending",
                    "verification_id": verification_id
                }
        
        # All checks passed, create token
        token = await create_token(self.session, user.ID, project.ID)
        auth_request.status = AuthStatus.SUCCESS
        await self.session.commit()
        
        return {
            "status": "success",
            "token": token.token
        }
    
    async def check_status(self, verification_id: UUID) -> Dict:
        """
        Check authentication status.
        
        Returns:
            Dict with status, token, message
        """
        auth_request = await self.auth_req_repo.get_by_verification_id(verification_id)
        if not auth_request:
            return {"status": "failed", "message": "verification not found"}
        
        # Check expiration
        if auth_request.expires_at < datetime.utcnow():
            if auth_request.status == AuthStatus.PENDING:
                auth_request.status = AuthStatus.EXPIRED
                await self.session.commit()
            return {"status": "expired", "message": "verification expired"}
        
        # Check 2FA status
        if auth_request.status == AuthStatus.PENDING:
            if auth_request.status2fa == TwoFactorStatus.PROCESSING:
                return {"status": "pending"}
            elif auth_request.status2fa == TwoFactorStatus.FAILED:
                auth_request.status = AuthStatus.FAILED
                await self.session.commit()
                return {"status": "failed", "message": "2FA verification failed"}
            elif auth_request.status2fa == TwoFactorStatus.DISABLED or auth_request.status2fa == TwoFactorStatus.PASSED:
                # If 2FA is disabled or passed, check if we can issue token
                if auth_request.user_id:
                    # Check quotas
                    allowed, error = await self.quota_service.check_token_request_quota(auth_request.user_id)
                    if not allowed:
                        return {"status": "failed", "message": error}
                    
                    allowed, error = await self.quota_service.check_tokens_per_hour_quota(auth_request.user_id)
                    if not allowed:
                        return {"status": "failed", "message": error}
                    
                    # Create token
                    token = await create_token(self.session, auth_request.user_id, auth_request.project_id)
                    auth_request.status = AuthStatus.SUCCESS
                    await self.session.commit()
                    
                    return {
                        "status": "success",
                        "token": token.token
                    }
        
        # Return current status
        if auth_request.status == AuthStatus.SUCCESS:
            # Token already issued, but request not cleaned up yet
            return {"status": "success", "message": "Token already issued"}
        
        return {"status": auth_request.status.value}
    
    async def handle_external_callback(
        self,
        verification_id: UUID,
        callback_status: str,
        request: Request
    ) -> bool:
        """
        Handle external auth callback.
        
        Returns:
            True if processed successfully
        """
        # Optional: Check IP whitelist
        if settings.EXTERNAL_AUTH_ALLOWED_IPS:
            client_ip = self._get_client_ip(request)
            if client_ip not in settings.EXTERNAL_AUTH_ALLOWED_IPS:
                return False
        
        auth_request = await self.auth_req_repo.get_by_verification_id(verification_id)
        if not auth_request:
            return False
        
        if callback_status == "success":
            # Find user by username
            user = await self.user_repo.get_by_name(auth_request.username)
            if user and user.active:
                # Check if user belongs to project
                from repositories.user_to_project_repository import UserToProjectRepository
                user_to_project_repo = UserToProjectRepository(self.session)
                user_to_project = await user_to_project_repo.get_by_user_and_project(
                    user.ID, auth_request.project_id
                )
                if user_to_project:
                    auth_request.user_id = user.ID
                    # Check 2FA
                    if self.two_factor.is_enabled():
                        success, _ = await self.two_factor.initiate_2fa(auth_request)
                        if not success:
                            auth_request.status = AuthStatus.FAILED
                        else:
                            # Status remains PENDING until 2FA completes
                            pass
                    else:
                        # No 2FA, check quotas and issue token
                        allowed, _ = await self.quota_service.check_token_request_quota(user.ID)
                        if allowed:
                            allowed, _ = await self.quota_service.check_tokens_per_hour_quota(user.ID)
                            if allowed:
                                token = await create_token(self.session, user.ID, auth_request.project_id)
                                auth_request.status = AuthStatus.SUCCESS
                            else:
                                auth_request.status = AuthStatus.FAILED
                        else:
                            auth_request.status = AuthStatus.FAILED
                else:
                    auth_request.status = AuthStatus.FAILED
            else:
                auth_request.status = AuthStatus.FAILED
        else:
            auth_request.status = AuthStatus.FAILED
        
        await self.session.commit()
        return True
    
    async def handle_2fa_callback(
        self,
        verification_id: UUID,
        callback_status: str
    ) -> bool:
        """Handle 2FA callback."""
        return await self.two_factor.handle_2fa_callback(
            verification_id,
            callback_status
        )

    async def login(self, username: str, password: str, project_secret: UUID) -> Token:
        """
        User login and token creation.

        Args:
            username: Username
            password: Password (plain text)
            project_secret: Project secret key

        Returns:
            Created token

        Raises:
            HTTPException: If credentials are invalid or project not found
        """
        # Check user
        user = await self.user_repo.get_by_name(username)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )

        # Check if user is active
        if not user.active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )

        # Check password
        if not verify_password(password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )

        # Check project by secret key
        project = await self.project_repo.get_by_secret(project_secret)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        # Check if project is active
        if not project.active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Project is inactive"
            )

        # Create token
        token = await create_token(self.session, user.ID, project.ID)
        return token

    async def logout(self, token: str) -> bool:
        """
        User logout (revoke token).

        Args:
            token: Token value

        Returns:
            True if token was revoked

        Raises:
            HTTPException: If token not found
        """
        success = await revoke_token(self.session, token)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Token not found"
            )
        return True

    async def get_user_projects(self, user_id: UUID) -> List[Project]:
        """
        Get list of user projects (optimized with JOIN).

        Args:
            user_id: User ID

        Returns:
            List of projects
        """
        from database.models import UserToProject, Project
        from sqlalchemy import select

        # Single query with JOIN instead of N+1
        query = select(Project).join(
            UserToProject, Project.ID == UserToProject.project_id
        ).filter(UserToProject.user_id == user_id)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())















