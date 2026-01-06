"""
AuthentityCore Client data models.
"""
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional, List, Dict, Any


class TokenResponse(BaseModel):
    """Token response."""
    token: str
    expires_at: datetime


class UserResponse(BaseModel):
    """User response."""
    ID: UUID
    name: str
    project_id: Optional[UUID] = None
    project_title: Optional[str] = None
    active: Optional[bool] = True
    data: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ProjectResponse(BaseModel):
    """Project response."""
    ID: UUID
    title: str
    secret: UUID
    active: Optional[bool] = True


class GroupResponse(BaseModel):
    """Group response."""
    ID: UUID
    project_id: UUID
    project_title: Optional[str] = None
    name: str
    active: Optional[bool] = True
    users_count: Optional[int] = 0
    permissions_count: Optional[int] = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class PermissionResponse(BaseModel):
    """Permission response."""
    has_permission: bool
    user_id: UUID
    project_id: UUID
    entity_id: UUID
    item_id: Optional[str] = None


class PermissionDetailResponse(BaseModel):
    """Permission detail response."""
    ID: UUID
    entity_id: UUID
    entity_title: Optional[str] = None
    item_id: Optional[str] = None
    permissions: str
    user_id: Optional[UUID] = None
    user_name: Optional[str] = None
    group_id: Optional[UUID] = None
    group_name: Optional[str] = None
    project_id: Optional[UUID] = None
    project_title: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class ExternalObjectResponse(BaseModel):
    """External object response."""
    ID: UUID
    project_id: UUID
    project_title: Optional[str] = None
    title: str
    data: Optional[Dict[str, Any]] = None
    permissions_count: Optional[int] = 0
    user_permissions_count: Optional[int] = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class PaginatedResponse(BaseModel):
    """Paginated response."""
    items: List[Any]
    total: Optional[int] = None
    skip: int
    limit: int

