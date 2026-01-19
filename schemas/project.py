"""
Schemas for projects.
"""
from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import Optional, List


class ProjectCreate(BaseModel):
    """Project creation."""
    title: str
    owner_id: Optional[UUID] = None  # Owner user ID (None means created by system)
    active: Optional[bool] = True  # Project active status


class ProjectResponse(BaseModel):
    """Project data response."""
    ID: UUID
    title: str
    secret: UUID
    owner_id: Optional[UUID] = None  # NULL means created by system
    owner_name: Optional[str] = None  # Owner user name for readability
    active: Optional[bool] = True  # Project active status
    data: Optional[dict] = None  # Metadata: OAuth credentials, External auth config, etc.
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    users_count: Optional[int] = 0
    groups_count: Optional[int] = 0
    permissions_count: Optional[int] = 0
    user_permissions_count: Optional[int] = 0

    model_config = ConfigDict(from_attributes=True)


class PaginatedProjectResponse(BaseModel):
    """Paginated project response."""
    items: List[ProjectResponse]
    total: int
    page: int
    limit: int
    totalPages: int
