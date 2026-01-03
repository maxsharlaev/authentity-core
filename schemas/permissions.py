"""
Schemas for permissions.
"""
from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from database.models import PermissionsType


class PermissionCheck(BaseModel):
    """Permission check."""
    entity_id: UUID
    item_id: Optional[str] = None
    required_permission: PermissionsType


class PermissionResponse(BaseModel):
    """Permission response."""
    has_permission: bool
    user_id: UUID
    project_id: UUID
    entity_id: UUID
    item_id: Optional[str] = None
