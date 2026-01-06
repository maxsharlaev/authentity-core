"""
Key validators for different key types (Master, Project, User).
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from uuid import UUID

from database.session import get_db
from database.models import Project, Token
from repositories.project_repository import ProjectRepository
from repositories.token_repository import TokenRepository
from repositories.user_to_project_repository import UserToProjectRepository
from repositories.user_repository import UserRepository
from config import get_settings
from datetime import datetime

settings = get_settings()
security = HTTPBearer()


async def validate_master_key(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> bool:
    """
    Validate master key from environment.
    
    Args:
        credentials: HTTP authorization credentials
        
    Returns:
        True if master key is valid
        
    Raises:
        HTTPException: If master key is invalid
    """
    token_value = credentials.credentials
    master_key = settings.MASTER_KEY
    
    if token_value != master_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid master key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return True


async def validate_project_key(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> Project:
    """
    Validate project key (project secret).
    
    Args:
        credentials: HTTP authorization credentials
        db: Database session
        
    Returns:
        Project object
        
    Raises:
        HTTPException: If project key is invalid
    """
    token_value = credentials.credentials
    
    # Try to parse as UUID
    try:
        project_secret = UUID(token_value)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid project key format",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Find project by secret
    project_repo = ProjectRepository(db)
    project = await project_repo.get_by_secret(project_secret)
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid project key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if project is active
    if not project.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project is inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return project


async def validate_user_key(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> Token:
    """
    Validate user key (token).
    
    Args:
        credentials: HTTP authorization credentials
        db: Database session
        
    Returns:
        Token object
        
    Raises:
        HTTPException: If user key is invalid
    """
    token_value = credentials.credentials
    
    token_repo = TokenRepository(db)
    
    # Check token validity
    if not await token_repo.is_valid(token_value):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired user key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get token
    token_obj = await token_repo.get_by_token(token_value)
    
    if not token_obj:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return token_obj


async def validate_project_or_user_key(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> tuple[Optional[Project], Optional[Token]]:
    """
    Validate either project key or user key.
    
    Args:
        credentials: HTTP authorization credentials
        db: Database session
        
    Returns:
        Tuple of (Project, Token) - one will be None
        
    Raises:
        HTTPException: If neither key is valid
    """
    token_value = credentials.credentials
    
    # Try project key first
    try:
        project_secret = UUID(token_value)
        project_repo = ProjectRepository(db)
        project = await project_repo.get_by_secret(project_secret)
        if project and project.active:
            return project, None
    except (ValueError, Exception):
        pass
    
    # Try user key
    token_repo = TokenRepository(db)
    if await token_repo.is_valid(token_value):
        token_obj = await token_repo.get_by_token(token_value)
        if token_obj:
            return None, token_obj
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid project key or user key",
        headers={"WWW-Authenticate": "Bearer"},
    )


async def validate_master_or_project_key(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> tuple[Optional[bool], Optional[Project]]:
    """
    Validate either master key or project key.
    
    Args:
        credentials: HTTP authorization credentials
        db: Database session
        
    Returns:
        Tuple of (master_key_valid, Project) - if master key, Project is None
        
    Raises:
        HTTPException: If neither key is valid
    """
    token_value = credentials.credentials
    
    # Try master key first
    master_key = settings.MASTER_KEY
    if token_value == master_key:
        return True, None
    
    # Try project key
    try:
        project_secret = UUID(token_value)
        project_repo = ProjectRepository(db)
        project = await project_repo.get_by_secret(project_secret)
        if project and project.active:
            return None, project
    except (ValueError, Exception):
        pass
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid master key or project key",
        headers={"WWW-Authenticate": "Bearer"},
    )

