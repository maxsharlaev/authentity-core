"""
Authentication client.
"""
from typing import Optional, List
from uuid import UUID
from sso_client.base import BaseClient
from sso_client.models import TokenResponse, UserResponse, ProjectResponse


class AuthClient(BaseClient):
    """Client for authentication operations."""
    
    def login(self, username: str, password: str, project_secret: UUID) -> TokenResponse:
        """
        Login and obtain user token.
        
        Args:
            username: Username
            password: Password
            project_secret: Project secret key
        
        Returns:
            Token response
        """
        response = self.post(
            "/api/v1/auth/login",
            json={
                "username": username,
                "password": password,
                "project_secret": str(project_secret)
            },
            headers={"Content-Type": "application/json"}
        )
        return TokenResponse(**response.json())
    
    def logout(self) -> bool:
        """
        Logout (revoke user token).
        
        Returns:
            True if successful
        """
        self.post("/api/v1/auth/logout")
        return True
    
    def get_current_user(self) -> UserResponse:
        """
        Get current user information.
        
        Returns:
            User response
        """
        response = self.get("/api/v1/auth/me")
        return UserResponse(**response.json())
    
    def get_user_projects(self) -> List[ProjectResponse]:
        """
        Get list of projects for current user.
        
        Returns:
            List of project responses
        """
        response = self.get("/api/v1/auth/me/projects")
        return [ProjectResponse(**item) for item in response.json()]


