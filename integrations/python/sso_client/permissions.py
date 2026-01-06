"""
Permissions client.
"""
from typing import Optional, List, Dict, Any
from uuid import UUID
from sso_client.base import BaseClient
from sso_client.models import PermissionResponse, PermissionDetailResponse


class PermissionsClient(BaseClient):
    """Client for permission operations."""
    
    def check(
        self,
        entity_id: UUID,
        item_id: Optional[str],
        required_permission: str
    ) -> bool:
        """
        Check if user has required permission.
        
        Args:
            entity_id: Entity ID
            item_id: Item ID
            required_permission: Required permission (read, write, delete)
        
        Returns:
            True if user has permission
        """
        response = self.post(
            "/api/v1/permissions/check",
            json={
                "entity_id": str(entity_id),
                "item_id": item_id,
                "required_permission": required_permission
            }
        )
        result = PermissionResponse(**response.json())
        return result.has_permission
    
    def get_user_permissions(
        self,
        entity_id: Optional[UUID] = None
    ) -> Dict[str, Any]:
        """
        Get user permissions.
        
        Args:
            entity_id: Filter by entity ID
        
        Returns:
            Permissions response
        """
        params = {}
        if entity_id:
            params["entity_id"] = str(entity_id)
        
        response = self.get("/api/v1/permissions/me", params=params)
        return response.json()
    
    def create(
        self,
        project_id: UUID,
        entity_id: UUID,
        permissions: str,
        user_id: Optional[UUID] = None,
        group_id: Optional[UUID] = None,
        item_id: Optional[str] = None
    ) -> PermissionDetailResponse:
        """
        Create permission.
        
        Args:
            project_id: Project ID
            entity_id: Entity ID
            permissions: Permission type (read, write, delete)
            user_id: User ID (if user permission)
            group_id: Group ID (if group permission)
            item_id: Item ID
        
        Returns:
            Permission detail response
        """
        json_data = {
            "entity_id": str(entity_id),
            "permissions": permissions,
            "item_id": item_id
        }
        if user_id:
            json_data["user_id"] = str(user_id)
        if group_id:
            json_data["group_id"] = str(group_id)
        
        response = self.post(
            f"/api/v1/projects/{project_id}/permissions",
            json=json_data
        )
        return PermissionDetailResponse(**response.json())
    
    def list(
        self,
        project_id: UUID,
        skip: int = 0,
        limit: int = 100,
        user_id: Optional[UUID] = None,
        group_id: Optional[UUID] = None,
        entity_id: Optional[UUID] = None,
        permissions: Optional[str] = None,
        permission_type: Optional[str] = None,
        sort_by: Optional[str] = None,
        order: str = "asc"
    ) -> List[PermissionDetailResponse]:
        """
        List permissions.
        
        Args:
            project_id: Project ID
            skip: Number of records to skip
            limit: Maximum number of records
            user_id: Filter by user ID
            group_id: Filter by group ID
            entity_id: Filter by entity ID
            permissions: Filter by permission type
            permission_type: Filter by permission type (user, group, all)
            sort_by: Sort field
            order: Sort order
        
        Returns:
            List of permission detail responses
        """
        params = {
            "skip": skip,
            "limit": limit,
            "order": order
        }
        if user_id:
            params["user_id"] = str(user_id)
        if group_id:
            params["group_id"] = str(group_id)
        if entity_id:
            params["entity_id"] = str(entity_id)
        if permissions:
            params["permissions"] = permissions
        if permission_type:
            params["permission_type"] = permission_type
        if sort_by:
            params["sort_by"] = sort_by
        
        response = self.get(
            f"/api/v1/projects/{project_id}/permissions",
            params=params
        )
        return [PermissionDetailResponse(**item) for item in response.json()]
    
    def get_permission(self, project_id: UUID, permission_id: UUID) -> PermissionDetailResponse:
        """
        Get permission details.
        
        Args:
            project_id: Project ID
            permission_id: Permission ID
        
        Returns:
            Permission detail response
        """
        response = self.get(f"/api/v1/projects/{project_id}/permissions/{permission_id}")
        return PermissionDetailResponse(**response.json())
    
    def update(
        self,
        project_id: UUID,
        permission_id: UUID,
        entity_id: UUID,
        permissions: str,
        item_id: Optional[str] = None
    ) -> PermissionDetailResponse:
        """
        Update permission.
        
        Args:
            project_id: Project ID
            permission_id: Permission ID
            entity_id: Entity ID
            permissions: Permission type
            item_id: Item ID
        
        Returns:
            Permission detail response
        """
        response = self.put(
            f"/api/v1/projects/{project_id}/permissions/{permission_id}",
            json={
                "entity_id": str(entity_id),
                "permissions": permissions,
                "item_id": item_id
            }
        )
        return PermissionDetailResponse(**response.json())
    
    def delete(self, project_id: UUID, permission_id: UUID) -> bool:
        """
        Delete permission.
        
        Args:
            project_id: Project ID
            permission_id: Permission ID
        
        Returns:
            True if successful
        """
        self.delete_request(f"/api/v1/projects/{project_id}/permissions/{permission_id}")
        return True

