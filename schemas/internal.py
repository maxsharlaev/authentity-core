"""
Schemas for internal API.
"""
from pydantic import BaseModel, ConfigDict
from uuid import UUID
from typing import Optional, List, Dict, Any
from datetime import datetime
from database.models import PermissionsType


class GroupCreate(BaseModel):
    """Group creation."""
    name: str
    active: Optional[bool] = True  # Group active status


class GroupUpdate(BaseModel):
    """Group update."""
    name: Optional[str] = None
    active: Optional[bool] = None  # Group active status


class GroupResponse(BaseModel):
    """Group response."""
    ID: UUID
    project_id: UUID
    project_title: Optional[str] = None  # Project title for readability
    name: str
    active: Optional[bool] = True  # Group active status
    users_count: Optional[int] = 0  # Number of users in group
    permissions_count: Optional[int] = 0  # Number of permissions for group
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ExternalObjectCreate(BaseModel):
    """External object creation."""
    title: str
    data: Optional[Dict[str, Any]] = None


class ExternalObjectResponse(BaseModel):
    """External object response."""
    ID: UUID
    project_id: UUID
    project_title: Optional[str] = None  # Project title for readability
    title: str
    data: Optional[Dict[str, Any]] = None
    permissions_count: Optional[int] = 0  # Group permissions count
    user_permissions_count: Optional[int] = 0  # User permissions count
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class PermissionCreate(BaseModel):
    """Permission creation."""
    entity_id: UUID
    item_id: Optional[str] = None
    permissions: PermissionsType
    user_id: Optional[UUID] = None
    group_id: Optional[UUID] = None


class PermissionResponse(BaseModel):
    """Permission response."""
    ID: UUID
    entity_id: UUID
    entity_title: Optional[str] = None  # External object title for readability
    item_id: Optional[str] = None
    permissions: PermissionsType
    user_id: Optional[UUID] = None
    user_name: Optional[str] = None  # User name for readability
    group_id: Optional[UUID] = None
    group_name: Optional[str] = None  # Group name for readability
    project_id: Optional[UUID] = None  # Project ID for master admin view
    project_title: Optional[str] = None  # Project title for readability
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)















