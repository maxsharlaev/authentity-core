"""
Main AuthentityCore client.
"""
from typing import Optional
from uuid import UUID
from sso_client.base import BaseClient
from sso_client.auth import AuthClient
from sso_client.users import UsersClient
from sso_client.groups import GroupsClient
from sso_client.permissions import PermissionsClient
from sso_client.external_objects import ExternalObjectsClient


class AuthentityCoreClient:
    """Main AuthentityCore client."""
    
    def __init__(
        self,
        base_url: str,
        project_key: Optional[str] = None,
        user_token: Optional[str] = None
    ):
        """
        Initialize AuthentityCore client.
        
        Args:
            base_url: Base URL of AuthentityCore server
            project_key: Project key for project-level operations
            user_token: User token for user-level operations
        """
        self.base_url = base_url
        self.project_key = project_key
        self.user_token = user_token
        
        # Initialize clients
        auth_token = user_token or project_key
        self._base_client = BaseClient(base_url, auth_token)
        
        # User-level clients (use user_token if available, otherwise project_key)
        self._auth_client = AuthClient(base_url, user_token) if user_token else None
        
        # Project-level clients (require project_key)
        if project_key:
            project_auth = BaseClient(base_url, project_key)
            self._users_client = UsersClient(base_url, project_key)
            self._groups_client = GroupsClient(base_url, project_key)
            self._permissions_client = PermissionsClient(base_url, project_key)
            self._external_objects_client = ExternalObjectsClient(base_url, project_key)
        else:
            self._users_client = None
            self._groups_client = None
            self._permissions_client = None
            self._external_objects_client = None
    
    @property
    def auth(self) -> AuthClient:
        """Get authentication client."""
        if not self._auth_client:
            raise ValueError("User token required for auth operations. Use login() first or provide user_token.")
        return self._auth_client
    
    @property
    def users(self) -> UsersClient:
        """Get users client."""
        if not self._users_client:
            raise ValueError("Project key required for user management operations.")
        return self._users_client
    
    @property
    def groups(self) -> GroupsClient:
        """Get groups client."""
        if not self._groups_client:
            raise ValueError("Project key required for group management operations.")
        return self._groups_client
    
    @property
    def permissions(self) -> PermissionsClient:
        """Get permissions client."""
        if not self._permissions_client:
            raise ValueError("Project key or user token required for permission operations.")
        return self._permissions_client
    
    @property
    def external_objects(self) -> ExternalObjectsClient:
        """Get external objects client."""
        if not self._external_objects_client:
            raise ValueError("Project key required for external object management operations.")
        return self._external_objects_client
    
    def login(self, username: str, password: str, project_secret: UUID) -> "AuthentityCoreClient":
        """
        Login and create a new client with user token.
        
        Args:
            username: Username
            password: Password
            project_secret: Project secret key
        
        Returns:
            New AuthentityCoreClient instance with user token
        """
        # Create temporary auth client for login
        temp_auth = AuthClient(self.base_url)
        token_response = temp_auth.login(username, password, project_secret)
        
        # Return new client with user token
        return AuthentityCoreClient(
            base_url=self.base_url,
            project_key=self.project_key,
            user_token=token_response.token
        )

