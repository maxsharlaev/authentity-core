"""
Basic usage examples for AuthentityCore Client.
"""
from authentitycore_client import AuthentityCoreClient
from uuid import UUID

# Configuration
BASE_URL = "https://your-authentitycore-server.com"
PROJECT_KEY = "your-project-key"
PROJECT_SECRET = UUID("your-project-secret")
PROJECT_ID = UUID("660e8400-e29b-41d4-a716-446655440000")


def example_login():
    """Example: User login."""
    # Initialize client with project key
    client = AuthentityCoreClient(
        base_url=BASE_URL,
        project_key=PROJECT_KEY
    )
    
    # Login
    user_client = client.login(
        username="user@example.com",
        password="password123",
        project_secret=PROJECT_SECRET
    )
    
    # Get current user info
    user = user_client.auth.get_current_user()
    print(f"Logged in as: {user.name}")
    print(f"Project: {user.project_title}")
    print(f"User data: {user.data}")
    
    # Get user projects
    projects = user_client.auth.get_user_projects()
    print(f"User has access to {len(projects)} projects")
    
    # Logout
    user_client.auth.logout()
    print("Logged out")


def example_permission_check():
    """Example: Permission check."""
    # Initialize with user token (obtained from login)
    user_token = "your-user-token"
    client = AuthentityCoreClient(
        base_url=BASE_URL,
        user_token=user_token
    )
    
    # Check permission
    entity_id = UUID("550e8400-e29b-41d4-a716-446655440000")
    item_id = "document-123"
    
    has_write = client.permissions.check(
        entity_id=entity_id,
        item_id=item_id,
        required_permission="write"
    )
    
    if has_write:
        print("User has write permission")
    else:
        print("User does not have write permission")
    
    # Get all user permissions
    permissions = client.permissions.get_user_permissions()
    print(f"User has {len(permissions['permissions'])} permissions")


def example_user_management():
    """Example: User management."""
    # Initialize with project key
    client = AuthentityCoreClient(
        base_url=BASE_URL,
        project_key=PROJECT_KEY
    )
    
    # Create user
    user = client.users.create(
        project_id=PROJECT_ID,
        name="newuser@example.com",
        password="password123",
        active=True,
        data={"status": "active", "tier": "premium"}
    )
    print(f"Created user: {user.ID}")
    
    # List users
    users = client.users.list(
        project_id=PROJECT_ID,
        skip=0,
        limit=100,
        search="example.com"
    )
    print(f"Found {len(users)} users")
    
    # Get user details
    user_details = client.users.get_user(PROJECT_ID, user.ID)
    print(f"User: {user_details.name}, Active: {user_details.active}")
    
    # Update user
    updated_user = client.users.update(
        project_id=PROJECT_ID,
        user_id=user.ID,
        active=False,
        data={"status": "suspended"}
    )
    print(f"Updated user: {updated_user.name}, Active: {updated_user.active}")
    
    # Delete user
    client.users.delete(PROJECT_ID, user.ID)
    print("User deleted")


if __name__ == "__main__":
    print("=== Login Example ===")
    example_login()
    
    print("\n=== Permission Check Example ===")
    example_permission_check()
    
    print("\n=== User Management Example ===")
    example_user_management()

