"""
SQLAlchemy models for AuthentityCore according to ERD schema.
"""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Text, Enum as SQLEnum, Index, Boolean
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


class AuthProviderType(enum.Enum):
    """Authentication provider type."""
    PASSWORD = "password"
    OAUTH = "oauth"
    EXTERNAL = "external"


class AuthStatus(enum.Enum):
    """Authentication request status."""
    SUCCESS = "success"
    FAILED = "failed"
    PENDING = "pending"
    EXPIRED = "expired"


class TwoFactorStatus(enum.Enum):
    """Two-factor authentication status."""
    DISABLED = "disabled"
    PASSED = "passed"
    FAILED = "failed"
    PROCESSING = "processing"


class User(Base):
    """Users table."""
    __tablename__ = "users"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False, unique=True)
    password = Column(String, nullable=False)  # Hashed password
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.ID"), nullable=True, index=True)  # NULL for zero users
    active = Column(Boolean, nullable=False, default=True)  # User active status
    data = Column(JSON, nullable=True)  # Metadata for extended logic (statuses, flags, etc.)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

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
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.ID"), nullable=True, index=True)  # NULL means created by system
    active = Column(Boolean, nullable=False, default=True)  # Project active status
    data = Column(JSON, nullable=True)  # Metadata: OAuth credentials, External auth config, etc.
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    owner = relationship("User", foreign_keys=[owner_id])  # Project creator
    user_to_projects = relationship("UserToProject", back_populates="project", cascade="all, delete-orphan")
    user_groups = relationship("UserGroup", back_populates="project", cascade="all, delete-orphan")
    external_objects = relationship("ExternalObjects", back_populates="project", cascade="all, delete-orphan")
    authorization_requests = relationship("AuthorizationRequest", back_populates="project", cascade="all, delete-orphan")


class UserToProject(Base):
    """Users to projects relationship (many-to-many)."""
    __tablename__ = "user_to_project"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.ID"), nullable=False, index=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.ID"), nullable=False, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="user_to_projects")
    project = relationship("Project", back_populates="user_to_projects")
    tokens = relationship("Token", back_populates="user_to_project", cascade="all, delete-orphan")

    # Composite index for common queries
    __table_args__ = (
        Index('idx_user_to_project_user_project', 'user_id', 'project_id'),
    )


class Token(Base):
    """Tokens table for authorization."""
    __tablename__ = "tokens"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    token = Column(String, nullable=False, unique=True, index=True)
    user_to_project_id = Column(UUID(as_uuid=True), ForeignKey("user_to_project.ID"), nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user_to_project = relationship("UserToProject", back_populates="tokens")


class UserGroup(Base):
    """User groups table within a project."""
    __tablename__ = "user_groups"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.ID"), nullable=False)
    name = Column(String, nullable=False)
    active = Column(Boolean, nullable=False, default=True)  # Group active status
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="user_groups")
    user_to_user_groups = relationship("UserToUserGroup", back_populates="user_group", cascade="all, delete-orphan")
    group_permissions = relationship("GroupPermissions", back_populates="user_group", cascade="all, delete-orphan")


class UserToUserGroup(Base):
    """Users to user groups relationship (many-to-many)."""
    __tablename__ = "user_to_user_group"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.ID"), nullable=False, index=True)
    group_id = Column(UUID(as_uuid=True), ForeignKey("user_groups.ID"), nullable=False, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="user_to_user_groups")
    user_group = relationship("UserGroup", back_populates="user_to_user_groups")

    # Composite index for common queries
    __table_args__ = (
        Index('idx_user_to_group_user_group', 'user_id', 'group_id'),
    )


class ExternalObjects(Base):
    """External objects table for which permissions are configured."""
    __tablename__ = "external_objects"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.ID"), nullable=False)
    title = Column(String, nullable=False)
    data = Column(JSON, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="external_objects")
    group_permissions = relationship("GroupPermissions", back_populates="external_object", cascade="all, delete-orphan")
    user_permissions = relationship("UserPermissions", back_populates="external_object", cascade="all, delete-orphan")


class GroupPermissions(Base):
    """Group access permissions for external objects."""
    __tablename__ = "group_permissions"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    group_id = Column(UUID(as_uuid=True), ForeignKey("user_groups.ID"), nullable=False, index=True)
    entity_id = Column(UUID(as_uuid=True), ForeignKey("external_objects.ID"), nullable=False, index=True)
    item_id = Column(String, nullable=True)  # EK - External Key, can be a string for flexibility
    permissions = Column(SQLEnum(PermissionsType), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user_group = relationship("UserGroup", back_populates="group_permissions")
    external_object = relationship("ExternalObjects", back_populates="group_permissions")

    # Composite indexes for common queries
    __table_args__ = (
        Index('idx_group_permissions_group_entity', 'group_id', 'entity_id'),
        Index('idx_group_permissions_group_entity_item', 'group_id', 'entity_id', 'item_id'),
    )


class UserPermissions(Base):
    """Individual user access permissions for external objects."""
    __tablename__ = "user_permissions"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.ID"), nullable=False, index=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.ID"), nullable=False, index=True)  # Прямая связь с проектом
    entity_id = Column(UUID(as_uuid=True), ForeignKey("external_objects.ID"), nullable=False, index=True)
    item_id = Column(String, nullable=True)  # EK - External Key, can be a string for flexibility
    permissions = Column(SQLEnum(PermissionsType), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="user_permissions")
    project = relationship("Project")  # Прямая связь с проектом
    external_object = relationship("ExternalObjects", back_populates="user_permissions")

    # Composite indexes for common queries
    __table_args__ = (
        Index('idx_user_permissions_user_project', 'user_id', 'project_id'),
        Index('idx_user_permissions_user_project_entity', 'user_id', 'project_id', 'entity_id'),
        Index('idx_user_permissions_user_project_entity_item', 'user_id', 'project_id', 'entity_id', 'item_id'),
    )


class AuthorizationRequest(Base):
    """Authorization requests table for multi-provider authentication."""
    __tablename__ = "authorization_requests"

    ID = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    verification_id = Column(UUID(as_uuid=True), nullable=False, unique=True, index=True)
    username = Column(String, nullable=False, index=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.ID"), nullable=False, index=True)
    provider_type = Column(SQLEnum(AuthProviderType), nullable=False, index=True)
    provider_name = Column(String, nullable=True)  # For OAuth: "google", "github", etc.
    status = Column(SQLEnum(AuthStatus), nullable=False, default=AuthStatus.PENDING, index=True)
    status2fa = Column(SQLEnum(TwoFactorStatus), nullable=False, default=TwoFactorStatus.DISABLED)
    data = Column(Text, nullable=True)  # Metadata as string (for External provider)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.ID"), nullable=True, index=True)
    ip_address = Column(String, nullable=True)  # For quota tracking
    expires_at = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="authorization_requests")
    user = relationship("User")

    # Composite indexes
    __table_args__ = (
        Index('idx_auth_req_project_status', 'project_id', 'status'),
        Index('idx_auth_req_user_created', 'user_id', 'created_at'),
        Index('idx_auth_req_expires', 'expires_at'),
    )
