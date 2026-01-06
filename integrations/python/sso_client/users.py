"""
Users client.
"""
from typing import Optional, List, Dict, Any
from uuid import UUID
from sso_client.base import BaseClient
from sso_client.models import UserResponse


class UsersClient(BaseClient):
    """Client for user management operations."""
    
    def create(
        self,
        project_id: UUID,
        name: str,
        password: str,
        active: Optional[bool] = True,
        data: Optional[Dict[str, Any]] = None
    ) -> UserResponse:
        """
        Create user.
        
        Args:
            project_id: Project ID
            name: Username
            password: Password
            active: Active status
            data: Metadata
        
        Returns:
            User response
        """
        response = self.post(
            f"/api/v1/projects/{project_id}/users",
            json={
                "name": name,
                "password": password,
                "active": active,
                "data": data
            }
        )
        return UserResponse(**response.json())
    
    def list(
        self,
        project_id: UUID,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        sort_by: Optional[str] = None,
        order: str = "asc"
    ) -> List[UserResponse]:
        """
        List users.
        
        Args:
            project_id: Project ID
            skip: Number of records to skip
            limit: Maximum number of records
            search: Search string
            sort_by: Sort field
            order: Sort order
        
        Returns:
            List of user responses
        """
        params = {
            "skip": skip,
            "limit": limit,
            "order": order
        }
        if search:
            params["search"] = search
        if sort_by:
            params["sort_by"] = sort_by
        
        response = self.get(f"/api/v1/projects/{project_id}/users", params=params)
        return [UserResponse(**item) for item in response.json()]
    
    def get_user(self, project_id: UUID, user_id: UUID) -> UserResponse:
        """
        Get user details.
        
        Args:
            project_id: Project ID
            user_id: User ID
        
        Returns:
            User response
        """
        response = self.get(f"/api/v1/projects/{project_id}/users/{user_id}")
        return UserResponse(**response.json())
    
    def update(
        self,
        project_id: UUID,
        user_id: UUID,
        name: Optional[str] = None,
        password: Optional[str] = None,
        active: Optional[bool] = None,
        data: Optional[Dict[str, Any]] = None
    ) -> UserResponse:
        """
        Update user.
        
        Args:
            project_id: Project ID
            user_id: User ID
            name: New username
            password: New password
            active: Active status
            data: Metadata
        
        Returns:
            User response
        """
        update_data = {}
        if name is not None:
            update_data["name"] = name
        if password is not None:
            update_data["password"] = password
        if active is not None:
            update_data["active"] = active
        if data is not None:
            update_data["data"] = data
        
        response = self.put(
            f"/api/v1/projects/{project_id}/users/{user_id}",
            json=update_data
        )
        return UserResponse(**response.json())
    
    def delete(self, project_id: UUID, user_id: UUID) -> bool:
        """
        Delete user.
        
        Args:
            project_id: Project ID
            user_id: User ID
        
        Returns:
            True if successful
        """
        self.delete_request(f"/api/v1/projects/{project_id}/users/{user_id}")
        return True

