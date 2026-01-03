"""
SQLAlchemy models for SSO project according to ERD schema.
"""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, declarative_base
import enum

Base = declarative_base()


class PermissionsType(enum.Enum):
    """Permission type."""
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    ADMIN = "admin"


class User(Base):
    """Users table."""
    __tablename__ = "user"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False, unique=True)
    password = Column(String, nullable=False)  # Hashed password
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.ID"), nullable=True)  # NULL for zero users

    # Relationships
    project = relationship("Project", foreign_keys=[project_id])  # Project where user was created
    user_to_projects = relationship("UserToProject", back_populates="user", cascade="all, delete-orphan")
    user_to_user_groups = relationship("UserToUserGroup", back_populates="user", cascade="all, delete-orphan")
    user_permissions = relationship("UserPermissions", back_populates="user", cascade="all, delete-orphan")

    @property
    def is_zero_user(self) -> bool:
        """Check if user is a zero user."""
        return self.project_id is None


class Project(Base):
    """Projects table."""
    __tablename__ = "projects"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String, nullable=False)
    secret = Column(UUID(as_uuid=True), nullable=False, unique=True, default=uuid.uuid4)

    # Relationships
    user_to_projects = relationship("UserToProject", back_populates="project", cascade="all, delete-orphan")
    user_groups = relationship("UserGroup", back_populates="project", cascade="all, delete-orphan")
    external_objects = relationship("ExternalObjects", back_populates="project", cascade="all, delete-orphan")


class UserToProject(Base):
    """Users to projects relationship (many-to-many)."""
    __tablename__ = "user_to_project"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.ID"), nullable=False)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.ID"), nullable=False)

    # Relationships
    user = relationship("User", back_populates="user_to_projects")
    project = relationship("Project", back_populates="user_to_projects")
    tokens = relationship("Token", back_populates="user_to_project", cascade="all, delete-orphan")


class Token(Base):
    """Tokens table for authorization."""
    __tablename__ = "tokens"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    token = Column(String, nullable=False, unique=True, index=True)
    user_to_project_id = Column(UUID(as_uuid=True), ForeignKey("user_to_project.ID"), nullable=False)
    expires_at = Column(DateTime, nullable=False)

    # Relationships
    user_to_project = relationship("UserToProject", back_populates="tokens")


class UserGroup(Base):
    """User groups table within a project."""
    __tablename__ = "user_group"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.ID"), nullable=False)
    name = Column(String, nullable=False)

    # Relationships
    project = relationship("Project", back_populates="user_groups")
    user_to_user_groups = relationship("UserToUserGroup", back_populates="user_group", cascade="all, delete-orphan")
    group_permissions = relationship("GroupPermissions", back_populates="user_group", cascade="all, delete-orphan")


class UserToUserGroup(Base):
    """Users to user groups relationship (many-to-many)."""
    __tablename__ = "user_to_user_group"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.ID"), nullable=False)
    group_id = Column(UUID(as_uuid=True), ForeignKey("user_group.ID"), nullable=False)

    # Relationships
    user = relationship("User", back_populates="user_to_user_groups")
    user_group = relationship("UserGroup", back_populates="user_to_user_groups")


class ExternalObjects(Base):
    """External objects table for which permissions are configured."""
    __tablename__ = "external_objects"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.ID"), nullable=False)
    title = Column(String, nullable=False)
    data = Column(JSON, nullable=True)

    # Relationships
    project = relationship("Project", back_populates="external_objects")
    group_permissions = relationship("GroupPermissions", back_populates="external_object", cascade="all, delete-orphan")
    user_permissions = relationship("UserPermissions", back_populates="external_object", cascade="all, delete-orphan")


class GroupPermissions(Base):
    """Group access permissions for external objects."""
    __tablename__ = "group_permissions"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    group_id = Column(UUID(as_uuid=True), ForeignKey("user_group.ID"), nullable=False)
    entity_id = Column(UUID(as_uuid=True), ForeignKey("external_objects.ID"), nullable=False)
    item_id = Column(String, nullable=True)  # EK - External Key, can be a string for flexibility
    permissions = Column(SQLEnum(PermissionsType), nullable=False)

    # Relationships
    user_group = relationship("UserGroup", back_populates="group_permissions")
    external_object = relationship("ExternalObjects", back_populates="group_permissions")


class UserPermissions(Base):
    """Individual user access permissions for external objects."""
    __tablename__ = "user_permissions"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.ID"), nullable=False)
    entity_id = Column(UUID(as_uuid=True), ForeignKey("external_objects.ID"), nullable=False)
    item_id = Column(String, nullable=True)  # EK - External Key, can be a string for flexibility
    permissions = Column(SQLEnum(PermissionsType), nullable=False)

    # Relationships
    user = relationship("User", back_populates="user_permissions")
    external_object = relationship("ExternalObjects", back_populates="user_permissions")
