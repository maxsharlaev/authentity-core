"""
Project management examples for AuthentityCore Client.
"""
from authentitycore_client import AuthentityCoreClient
from uuid import UUID

# Configuration
BASE_URL = "https://your-authentitycore-server.com"
PROJECT_KEY = "your-project-key"
PROJECT_ID = UUID("660e8400-e29b-41d4-a716-446655440000")


def example_complete_workflow():
    """Example: Complete project management workflow."""
    # Initialize client
    client = AuthentityCoreClient(
        base_url=BASE_URL,
        project_key=PROJECT_KEY
    )
    
    # Step 1: Create users
    user1 = client.users.create(
        project_id=PROJECT_ID,
        name="editor@example.com",
        password="password123",
        active=True
    )
    print(f"Created user: {user1.name}")
    
    user2 = client.users.create(
        project_id=PROJECT_ID,
        name="viewer@example.com",
        password="password123",
        active=True
    )
    print(f"Created user: {user2.name}")
    
    # Step 2: Create groups
    editors_group = client.groups.create(
        project_id=PROJECT_ID,
        name="Editors",
        active=True
    )
    print(f"Created group: {editors_group.name}")
    
    viewers_group = client.groups.create(
        project_id=PROJECT_ID,
        name="Viewers",
        active=True
    )
    print(f"Created group: {viewers_group.name}")
    
    # Step 3: Add users to groups
    client.groups.add_user(PROJECT_ID, editors_group.ID, user1.ID)
    print(f"Added {user1.name} to {editors_group.name}")
    
    client.groups.add_user(PROJECT_ID, viewers_group.ID, user2.ID)
    print(f"Added {user2.name} to {viewers_group.name}")
    
    # Step 4: Create external objects
    document1 = client.external_objects.create(
        project_id=PROJECT_ID,
        title="Document 1",
        data={"type": "document", "category": "legal"}
    )
    print(f"Created external object: {document1.title}")
    
    document2 = client.external_objects.create(
        project_id=PROJECT_ID,
        title="Document 2",
        data={"type": "document", "category": "financial"}
    )
    print(f"Created external object: {document2.title}")
    
    # Step 5: Assign permissions to groups
    # Editors get write permission on Document 1
    perm1 = client.permissions.create(
        project_id=PROJECT_ID,
        entity_id=document1.ID,
        permissions="write",
        group_id=editors_group.ID
    )
    print(f"Assigned write permission to {editors_group.name} on {document1.title}")
    
    # Viewers get read permission on Document 1
    perm2 = client.permissions.create(
        project_id=PROJECT_ID,
        entity_id=document1.ID,
        permissions="read",
        group_id=viewers_group.ID
    )
    print(f"Assigned read permission to {viewers_group.name} on {document1.title}")
    
    # Viewers get read permission on Document 2
    perm3 = client.permissions.create(
        project_id=PROJECT_ID,
        entity_id=document2.ID,
        permissions="read",
        group_id=viewers_group.ID
    )
    print(f"Assigned read permission to {viewers_group.name} on {document2.title}")
    
    # Step 6: List all permissions
    all_permissions = client.permissions.list(
        project_id=PROJECT_ID,
        skip=0,
        limit=100
    )
    print(f"\nTotal permissions: {len(all_permissions)}")
    
    # Step 7: List group permissions
    editors_perms = client.groups.list_permissions(
        project_id=PROJECT_ID,
        group_id=editors_group.ID
    )
    print(f"\n{editors_group.name} has {len(editors_perms['permissions'])} permissions")
    
    # Step 8: List users in group
    editors_users = client.groups.list_users(
        project_id=PROJECT_ID,
        group_id=editors_group.ID
    )
    print(f"\n{editors_group.name} has {len(editors_users)} users")
    
    # Step 9: Edit/Update permission
    updated_perm = client.permissions.update(
        project_id=PROJECT_ID,
        permission_id=perm1.ID,
        entity_id=document1.ID,
        permissions="delete",
        item_id=None
    )
    print(f"\nEdited permission: {updated_perm.permissions} (changed from 'write' to 'delete')")
    
    # Step 10: Cleanup (optional)
    # client.permissions.delete(PROJECT_ID, perm1.ID)
    # client.permissions.delete(PROJECT_ID, perm2.ID)
    # client.permissions.delete(PROJECT_ID, perm3.ID)
    # client.groups.remove_user(PROJECT_ID, editors_group.ID, user1.ID)
    # client.groups.remove_user(PROJECT_ID, viewers_group.ID, user2.ID)
    # client.users.delete(PROJECT_ID, user1.ID)
    # client.users.delete(PROJECT_ID, user2.ID)
    # client.groups.delete(PROJECT_ID, editors_group.ID)
    # client.groups.delete(PROJECT_ID, viewers_group.ID)
    # client.external_objects.delete(PROJECT_ID, document1.ID)
    # client.external_objects.delete(PROJECT_ID, document2.ID)


def example_pagination():
    """Example: Working with pagination."""
    client = AuthentityCoreClient(
        base_url=BASE_URL,
        project_key=PROJECT_KEY
    )
    
    # Get all users with pagination
    all_users = []
    skip = 0
    limit = 100
    
    while True:
        users = client.users.list(
            project_id=PROJECT_ID,
            skip=skip,
            limit=limit
        )
        
        if not users:
            break
        
        all_users.extend(users)
        
        if len(users) < limit:
            break
        
        skip += limit
    
    print(f"Total users: {len(all_users)}")
    
    # Get all groups with search
    groups = client.groups.list(
        project_id=PROJECT_ID,
        skip=0,
        limit=100,
        search="Editor",
        active=True,
        sort_by="name",
        order="asc"
    )
    print(f"Found {len(groups)} groups matching 'Editor'")


if __name__ == "__main__":
    print("=== Complete Workflow Example ===")
    example_complete_workflow()
    
    print("\n=== Pagination Example ===")
    example_pagination()

