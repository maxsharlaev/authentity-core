"""
External API v1 - Authentication endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request, Query
from sqlalchemy.ext.asyncio import AsyncSession
from database.session import get_db
from database.models import User, Token
from controllers.auth_controller import AuthController
from auth.auth_dependencies import get_current_user, get_current_token
from schemas.auth import (
    LoginRequest, TokenResponse, UserResponse,
    AuthRequest, AuthResponse, AuthStatusResponse,
    ExternalAuthInitiateRequest, AuthCallbackRequest, OAuthRedirectResponse,
    TokenVerifyResponse
)
import uuid

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/login", response_model=AuthResponse)
async def login(
    login_data: AuthRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Universal authentication endpoint.
    
    Supports:
    - password: username + password
    - oauth: username + auth_code + provider_name
    - external: username + data (initiates external auth)
    
    Query params:
    - provider: password, oauth, or external (default: password)
    """
    controller = AuthController(db)
    result = await controller.authenticate(
        username=login_data.username,
        password=login_data.password,
        project_secret=login_data.project_secret,
        provider=login_data.provider or "password",
        provider_name=login_data.provider_name,
        auth_code=login_data.auth_code,
        data=login_data.data,
        request=request
    )
    return AuthResponse(**result)


@router.post("/login/password", response_model=TokenResponse)
async def login_password(
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Legacy password login (backward compatibility).
    """
    controller = AuthController(db)
    token = await controller.login(login_data.username, login_data.password, login_data.project_secret)
    return TokenResponse(
        token=token.token,
        expires_at=token.expires_at
    )


@router.get("/status/{verification_id}", response_model=AuthStatusResponse)
async def check_auth_status(
    verification_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Check authentication status by verification_id.
    """
    controller = AuthController(db)
    result = await controller.check_status(verification_id)
    return AuthStatusResponse(**result)


@router.post("/external/initiate", response_model=AuthResponse)
async def initiate_external_auth(
    auth_data: ExternalAuthInitiateRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Initiate external authentication (alternative endpoint).
    """
    controller = AuthController(db)
    result = await controller.authenticate(
        username=auth_data.username,
        password=None,
        project_secret=auth_data.project_secret,
        provider="external",
        provider_name=None,
        auth_code=None,
        data=auth_data.data,
        request=request
    )
    return AuthResponse(**result)


@router.post("/callback/external")
async def external_auth_callback(
    callback_data: AuthCallbackRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Callback endpoint for external authentication service.
    """
    controller = AuthController(db)
    success = await controller.handle_external_callback(
        callback_data.verification_id,
        callback_data.status,
        request
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to process callback"
        )
    return {"message": "Callback processed successfully"}


@router.post("/callback/2fa")
async def two_factor_callback(
    callback_data: AuthCallbackRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Callback endpoint for 2FA service.
    """
    controller = AuthController(db)
    success = await controller.handle_2fa_callback(
        callback_data.verification_id,
        callback_data.status
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to process 2FA callback"
        )
    return {"message": "2FA callback processed successfully"}


@router.get("/oauth/{provider}/redirect", response_model=OAuthRedirectResponse)
async def oauth_redirect(
    provider: str,
    project_secret: uuid.UUID = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Get OAuth redirect URL for authorization code flow.
    """
    from repositories.project_repository import ProjectRepository
    from config import get_settings
    from urllib.parse import urlencode
    import secrets
    
    settings = get_settings()
    project_repo = ProjectRepository(db)
    project = await project_repo.get_by_secret(project_secret)
    
    if not project or not project.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project or OAuth config not found"
        )
    
    oauth_config = project.data.get("oauth", {}).get(provider)
    if not oauth_config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"OAuth provider '{provider}' not configured"
        )
    
    # Build OAuth authorization URL
    auth_url = oauth_config.get("auth_url")
    client_id = oauth_config.get("client_id")
    redirect_uri = oauth_config.get("redirect_uri")
    scope = oauth_config.get("scope", "")
    
    # Generate state for security (should include project_secret)
    state = secrets.token_urlsafe(32)
    
    # Build full URL
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": scope,
        "state": state
    }
    redirect_url = f"{auth_url}?{urlencode(params)}"
    
    return OAuthRedirectResponse(redirect_url=redirect_url, state=state)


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


@router.get("/verify", response_model=TokenVerifyResponse)
async def verify_token(
    token_obj: Token = Depends(get_current_token),
    db: AsyncSession = Depends(get_db)
):
    """
    Verify JWT token and return claims.
    
    This endpoint validates the token signature and expiration,
    then returns all claims from the token.
    
    Token should be provided in Authorization header as Bearer token.
    """
    from auth.token_service import decode_jwt_token
    
    # Decode and get claims from JWT
    claims = decode_jwt_token(token_obj.token)
    
    if not claims:
        return TokenVerifyResponse(
            valid=False,
            message="Invalid or expired token"
        )
    
    return TokenVerifyResponse(
        valid=True,
        claims=claims
    )

