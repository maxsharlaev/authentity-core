"""
Schemas for internal API.
"""
from pydantic import BaseModel
from uuid import UUID
from typing import Optional, List, Dict, Any
from database.models import PermissionsType


class GroupCreate(BaseModel):
    """Group creation."""
    name: str


class GroupResponse(BaseModel):
    """Group response."""
    ID: UUID
    project_id: UUID
    name: str

    class Config:
        from_attributes = True


class ExternalObjectCreate(BaseModel):
    """External object creation."""
    title: str
    data: Optional[Dict[str, Any]] = None


class ExternalObjectResponse(BaseModel):
    """External object response."""
    ID: UUID
    project_id: UUID
    title: str
    data: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True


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
    item_id: Optional[str] = None
    permissions: PermissionsType
    user_id: Optional[UUID] = None
    group_id: Optional[UUID] = None

    class Config:
        from_attributes = True















