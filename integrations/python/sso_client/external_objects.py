"""
External objects client.
"""
from typing import Optional, List, Dict, Any
from uuid import UUID
from sso_client.base import BaseClient
from sso_client.models import ExternalObjectResponse


class ExternalObjectsClient(BaseClient):
    """Client for external object management operations."""
    
    def create(
        self,
        project_id: UUID,
        title: str,
        data: Optional[Dict[str, Any]] = None
    ) -> ExternalObjectResponse:
        """
        Create external object.
        
        Args:
            project_id: Project ID
            title: Object title
            data: Object data
        
        Returns:
            External object response
        """
        response = self.post(
            f"/api/v1/projects/{project_id}/external-objects",
            json={
                "title": title,
                "data": data
            }
        )
        return ExternalObjectResponse(**response.json())
    
    def list(
        self,
        project_id: UUID,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        sort_by: Optional[str] = None,
        order: str = "asc"
    ) -> List[ExternalObjectResponse]:
        """
        List external objects.
        
        Args:
            project_id: Project ID
            skip: Number of records to skip
            limit: Maximum number of records
            search: Search string
            sort_by: Sort field
            order: Sort order
        
        Returns:
            List of external object responses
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
            f"/api/v1/projects/{project_id}/external-objects",
            params=params
        )
        return [ExternalObjectResponse(**item) for item in response.json()]
    
    def get_object(self, project_id: UUID, object_id: UUID) -> ExternalObjectResponse:
        """
        Get external object details.
        
        Args:
            project_id: Project ID
            object_id: Object ID
        
        Returns:
            External object response
        """
        response = self.get(
            f"/api/v1/projects/{project_id}/external-objects/{object_id}"
        )
        return ExternalObjectResponse(**response.json())
    
    def update(
        self,
        project_id: UUID,
        object_id: UUID,
        title: str,
        data: Optional[Dict[str, Any]] = None
    ) -> ExternalObjectResponse:
        """
        Update external object.
        
        Args:
            project_id: Project ID
            object_id: Object ID
            title: New title
            data: New data
        
        Returns:
            External object response
        """
        response = self.put(
            f"/api/v1/projects/{project_id}/external-objects/{object_id}",
            json={
                "title": title,
                "data": data
            }
        )
        return ExternalObjectResponse(**response.json())
    
    def delete(self, project_id: UUID, object_id: UUID) -> bool:
        """
        Delete external object.
        
        Args:
            project_id: Project ID
            object_id: Object ID
        
        Returns:
            True if successful
        """
        self.delete_request(f"/api/v1/projects/{project_id}/external-objects/{object_id}")
        return True

