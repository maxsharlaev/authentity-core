"""
Groups client.
"""
from typing import Optional, List, Dict, Any
from uuid import UUID
from sso_client.base import BaseClient
from sso_client.models import GroupResponse


class GroupsClient(BaseClient):
    """Client for group management operations."""
    
    def create(
        self,
        project_id: UUID,
        name: str,
        active: Optional[bool] = True
    ) -> GroupResponse:
        """
        Create group.
        
        Args:
            project_id: Project ID
            name: Group name
            active: Active status
        
        Returns:
            Group response
        """
        response = self.post(
            f"/api/v1/projects/{project_id}/groups",
            json={
                "name": name,
                "active": active
            }
        )
        return GroupResponse(**response.json())
    
    def list(
        self,
        project_id: UUID,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        active: Optional[bool] = None,
        sort_by: Optional[str] = None,
        order: str = "asc"
    ) -> List[GroupResponse]:
        """
        List groups.
        
        Args:
            project_id: Project ID
            skip: Number of records to skip
            limit: Maximum number of records
            search: Search string
            active: Filter by active status
            sort_by: Sort field
            order: Sort order
        
        Returns:
            List of group responses
        """
        params = {
            "skip": skip,
            "limit": limit,
            "order": order
        }
        if search:
            params["search"] = search
        if active is not None:
            params["active"] = active
        if sort_by:
            params["sort_by"] = sort_by
        
        response = self.get(f"/api/v1/projects/{project_id}/groups", params=params)
        return [GroupResponse(**item) for item in response.json()]
    
    def get_group(self, project_id: UUID, group_id: UUID) -> GroupResponse:
        """
        Get group details.
        
        Args:
            project_id: Project ID
            group_id: Group ID
        
        Returns:
            Group response
        """
        response = self.get(f"/api/v1/projects/{project_id}/groups/{group_id}")
        return GroupResponse(**response.json())
    
    def update(
        self,
        project_id: UUID,
        group_id: UUID,
        name: Optional[str] = None,
        active: Optional[bool] = None
    ) -> GroupResponse:
        """
        Update group.
        
        Args:
            project_id: Project ID
            group_id: Group ID
            name: New group name
            active: Active status
        
        Returns:
            Group response
        """
        update_data = {}
        if name is not None:
            update_data["name"] = name
        if active is not None:
            update_data["active"] = active
        
        response = self.put(
            f"/api/v1/projects/{project_id}/groups/{group_id}",
            json=update_data
        )
        return GroupResponse(**response.json())
    
    def delete(self, project_id: UUID, group_id: UUID) -> bool:
        """
        Delete group.
        
        Args:
            project_id: Project ID
            group_id: Group ID
        
        Returns:
            True if successful
        """
        self.delete_request(f"/api/v1/projects/{project_id}/groups/{group_id}")
        return True
    
    def add_user(self, project_id: UUID, group_id: UUID, user_id: UUID) -> bool:
        """
        Add user to group.
        
        Args:
            project_id: Project ID
            group_id: Group ID
            user_id: User ID
        
        Returns:
            True if successful
        """
        self.post(f"/api/v1/projects/{project_id}/groups/{group_id}/users/{user_id}")
        return True
    
    def remove_user(self, project_id: UUID, group_id: UUID, user_id: UUID) -> bool:
        """
        Remove user from group.
        
        Args:
            project_id: Project ID
            group_id: Group ID
            user_id: User ID
        
        Returns:
            True if successful
        """
        self.delete_request(f"/api/v1/projects/{project_id}/groups/{group_id}/users/{user_id}")
        return True
    
    def list_users(
        self,
        project_id: UUID,
        group_id: UUID,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        sort_by: Optional[str] = None,
        order: str = "asc"
    ) -> List[Dict[str, Any]]:
        """
        List users in group.
        
        Args:
            project_id: Project ID
            group_id: Group ID
            skip: Number of records to skip
            limit: Maximum number of records
            search: Search string
            sort_by: Sort field
            order: Sort order
        
        Returns:
            List of user dictionaries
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
        
        response = self.get(
            f"/api/v1/projects/{project_id}/groups/{group_id}/users",
            params=params
        )
        return response.json()
    
    def list_permissions(
        self,
        project_id: UUID,
        group_id: UUID,
        skip: int = 0,
        limit: int = 100,
        entity_id: Optional[UUID] = None,
        permissions: Optional[str] = None,
        sort_by: Optional[str] = None,
        order: str = "asc"
    ) -> Dict[str, Any]:
        """
        List group permissions.
        
        Args:
            project_id: Project ID
            group_id: Group ID
            skip: Number of records to skip
            limit: Maximum number of records
            entity_id: Filter by entity ID
            permissions: Filter by permission type
            sort_by: Sort field
            order: Sort order
        
        Returns:
            Permissions response
        """
        params = {
            "skip": skip,
            "limit": limit,
            "order": order
        }
        if entity_id:
            params["entity_id"] = str(entity_id)
        if permissions:
            params["permissions"] = permissions
        if sort_by:
            params["sort_by"] = sort_by
        
        response = self.get(
            f"/api/v1/projects/{project_id}/groups/{group_id}/permissions",
            params=params
        )
        return response.json()

