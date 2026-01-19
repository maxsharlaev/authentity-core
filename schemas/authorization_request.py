"""
Schemas for authorization requests.
"""
from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import Optional
from database.models import AuthProviderType, AuthStatus, TwoFactorStatus


class AuthorizationRequestResponse(BaseModel):
    """Authorization request response."""
    ID: UUID
    verification_id: UUID
    username: str
    project_id: UUID
    project_title: Optional[str] = None  # Project title for readability
    provider_type: str  # AuthProviderType: password, oauth, external
    provider_name: Optional[str] = None  # For OAuth: "google", "github", etc.
    status: str  # AuthStatus: success, failed, pending, expired
    status2fa: str  # TwoFactorStatus: disabled, passed, failed, processing
    data: Optional[str] = None  # Metadata as string (for External provider)
    user_id: Optional[UUID] = None
    user_name: Optional[str] = None  # User name for readability
    ip_address: Optional[str] = None  # For quota tracking
    expires_at: datetime
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

