"""
Schemas for authorization.
"""
from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import Optional, Dict, Any, Literal


class LoginRequest(BaseModel):
    """Login request (legacy)."""
    username: str
    password: str
    project_secret: UUID


class AuthRequest(BaseModel):
    """Universal authentication request."""
    username: str
    password: Optional[str] = None  # For password provider
    project_secret: UUID
    provider: Optional[str] = "password"  # password, oauth, external
    provider_name: Optional[str] = None  # For OAuth: "google", etc.
    auth_code: Optional[str] = None  # For OAuth
    data: Optional[str] = None  # For External provider


class AuthResponse(BaseModel):
    """Authentication response."""
    status: Literal["success", "failed", "pending"]
    token: Optional[str] = None
    verification_id: Optional[UUID] = None
    message: Optional[str] = None  # Error message: "service failed", "wrong credentials", "quota reached"


class AuthStatusResponse(BaseModel):
    """Authentication status check response."""
    status: Literal["success", "failed", "pending", "expired"]
    token: Optional[str] = None
    message: Optional[str] = None


class ExternalAuthInitiateRequest(BaseModel):
    """External auth initiation request."""
    username: str
    data: Optional[str] = None
    project_secret: UUID


class AuthCallbackRequest(BaseModel):
    """Callback request from external services."""
    verification_id: UUID
    status: Literal["success", "failed"]


class OAuthRedirectResponse(BaseModel):
    """OAuth redirect URL response."""
    redirect_url: str
    state: Optional[str] = None


class TokenResponse(BaseModel):
    """Token response."""
    token: str
    expires_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    """User creation."""
    name: str
    password: str
    active: Optional[bool] = True
    data: Optional[Dict[str, Any]] = None  # Metadata for extended logic


class UserUpdate(BaseModel):
    """User update."""
    name: Optional[str] = None
    password: Optional[str] = None
    active: Optional[bool] = None
    data: Optional[Dict[str, Any]] = None  # Metadata for extended logic


class UserResponse(BaseModel):
    """User data response."""
    ID: UUID
    name: str
    project_id: Optional[UUID] = None
    project_title: Optional[str] = None  # Project title for readability
    active: Optional[bool] = True
    data: Optional[Dict[str, Any]] = None  # Metadata for extended logic
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class TokenVerifyResponse(BaseModel):
    """Token verification response with JWT claims."""
    valid: bool
    claims: Optional[Dict[str, Any]] = None
    message: Optional[str] = None  # Error message if invalid
