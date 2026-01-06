"""
Controller for authentication operations.
"""
from typing import List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from database.models import User, Token, Project
from repositories.user_repository import UserRepository
from repositories.project_repository import ProjectRepository
from auth.token_service import create_token, revoke_token
from auth.password_service import verify_password
from controllers.base_controller import BaseController


class AuthController(BaseController):
    """Controller for authentication operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(session)
        self.user_repo = UserRepository(session)
        self.project_repo = ProjectRepository(session)

    async def login(self, username: str, password: str, project_secret: UUID) -> Token:
        """
        User login and token creation.

        Args:
            username: Username
            password: Password (plain text)
            project_secret: Project secret key

        Returns:
            Created token

        Raises:
            HTTPException: If credentials are invalid or project not found
        """
        # Check user
        user = await self.user_repo.get_by_name(username)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )

        # Check if user is active
        if not user.active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )

        # Check password
        if not verify_password(password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )

        # Check project by secret key
        project = await self.project_repo.get_by_secret(project_secret)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        # Check if project is active
        if not project.active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Project is inactive"
            )

        # Create token
        token = await create_token(self.session, user.ID, project.ID)
        return token

    async def logout(self, token: str) -> bool:
        """
        User logout (revoke token).

        Args:
            token: Token value

        Returns:
            True if token was revoked

        Raises:
            HTTPException: If token not found
        """
        success = await revoke_token(self.session, token)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Token not found"
            )
        return True

    async def get_user_projects(self, user_id: UUID) -> List[Project]:
        """
        Get list of user projects (optimized with JOIN).

        Args:
            user_id: User ID

        Returns:
            List of projects
        """
        from database.models import UserToProject, Project
        from sqlalchemy import select

        # Single query with JOIN instead of N+1
        query = select(Project).join(
            UserToProject, Project.ID == UserToProject.project_id
        ).filter(UserToProject.user_id == user_id)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())















