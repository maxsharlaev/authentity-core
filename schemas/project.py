"""
Schemas for projects.
"""
from pydantic import BaseModel
from uuid import UUID


class ProjectCreate(BaseModel):
    """Project creation."""
    title: str


class ProjectResponse(BaseModel):
    """Project data response."""
    ID: UUID
    title: str
    secret: UUID

    class Config:
        from_attributes = True
