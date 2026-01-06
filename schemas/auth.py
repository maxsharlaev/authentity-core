"""
Schemas for authorization.
"""
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional, Dict, Any


class LoginRequest(BaseModel):
    """Login request."""
    username: str
    password: str
    project_secret: UUID


class TokenResponse(BaseModel):
    """Token response."""
    token: str
    expires_at: datetime

    class Config:
        from_attributes = True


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

    class Config:
        from_attributes = True
