"""
Schemas for authorization.
"""
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime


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


class UserResponse(BaseModel):
    """User data response."""
    ID: UUID
    name: str

    class Config:
        from_attributes = True
