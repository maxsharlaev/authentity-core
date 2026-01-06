"""
Advanced Example 3: Permission Management

This example demonstrates:
- Creating external objects
- Assigning permissions to groups
- Assigning permissions to individual users
- Listing permissions
- Updating permissions
- Deleting permissions
"""
import os
from dotenv import load_dotenv
from uuid import UUID
from authentitycore_client import AuthentityCoreClient

# Load environment variables
load_dotenv()

# Configuration from .env
BASE_URL = os.getenv("BASE_URL")
PROJECT_KEY = os.getenv("PROJECT_KEY")
PROJECT_ID = UUID(os.getenv("PROJECT_ID"))


def main():
    """Run permission management example."""
    print("=== AuthentityCore: Permission Management Example ===\n")
    
    # Initialize client
    client = AuthentityCoreClient(
        base_url=BASE_URL,
        project_key=PROJECT_KEY
    )
    print("✓ Client initialized\n")
    
    created_objects = []
    created_permissions = []
    created_groups = []
    created_users = []
    
    try:
        # Create test data
        print("1. Creating test data...")
        
        # Create users
        user1 = client.users.create(
            project_id=PROJECT_ID,
            name="permuser1@example.com",
            password="SecurePass123!",
            active=True
        )
        created_users.append(user1)
        print(f"   ✓ Created user: {user1.name}")
        
        # Create groups
        editors_group = client.groups.create(
            project_id=PROJECT_ID,
            name="Editors",
            active=True
        )
        created_groups.append(editors_group)
        print(f"   ✓ Created group: {editors_group.name}")
        
        viewers_group = client.groups.create(
            project_id=PROJECT_ID,
            name="Viewers",
            active=True
        )
        created_groups.append(viewers_group)
        print(f"   ✓ Created group: {viewers_group.name}")
        
        # Add user to group
        client.groups.add_user(PROJECT_ID, editors_group.ID, user1.ID)
        print(f"   ✓ Added {user1.name} to {editors_group.name}")
        
        # Create external objects
        doc1 = client.external_objects.create(
            project_id=PROJECT_ID,
            title="Document Collection 1",
            data={"type": "collection", "category": "documents"}
        )
        created_objects.append(doc1)
        print(f"   ✓ Created object: {doc1.title} (ID: {doc1.ID})")
        
        doc2 = client.external_objects.create(
            project_id=PROJECT_ID,
            title="Document Collection 2",
            data={"type": "collection", "category": "financial"}
        )
        created_objects.append(doc2)
        print(f"   ✓ Created object: {doc2.title} (ID: {doc2.ID})\n")
        
        # Assign permissions to groups
        print("2. Assigning permissions to groups...")
        perm1 = client.permissions.create(
            project_id=PROJECT_ID,
            entity_id=doc1.ID,
            item_id=None,
            permissions="write",
            group_id=editors_group.ID
        )
        created_permissions.append(perm1)
        print(f"   ✓ Assigned 'write' permission to {editors_group.name} on {doc1.title}")
        
        perm2 = client.permissions.create(
            project_id=PROJECT_ID,
            entity_id=doc1.ID,
            item_id=None,
            permissions="read",
            group_id=viewers_group.ID
        )
        created_permissions.append(perm2)
        print(f"   ✓ Assigned 'read' permission to {viewers_group.name} on {doc1.title}")
        
        perm3 = client.permissions.create(
            project_id=PROJECT_ID,
            entity_id=doc2.ID,
            item_id=None,
            permissions="read",
            group_id=viewers_group.ID
        )
        created_permissions.append(perm3)
        print(f"   ✓ Assigned 'read' permission to {viewers_group.name} on {doc2.title}\n")
        
        # Assign permission to individual user
        print("3. Assigning permission to individual user...")
        perm4 = client.permissions.create(
            project_id=PROJECT_ID,
            entity_id=doc1.ID,
            item_id="document-123",  # Specific item
            permissions="delete",
            user_id=user1.ID
        )
        created_permissions.append(perm4)
        print(f"   ✓ Assigned 'delete' permission to {user1.name} on {doc1.title} (item: document-123)\n")
        
        # List all permissions
        print("4. Listing all permissions...")
        all_perms = client.permissions.list(
            project_id=PROJECT_ID,
            skip=0,
            limit=100
        )
        print(f"   ✓ Found {len(all_perms)} permission(s)")
        for perm in all_perms:
            perm_type = "Group" if perm.group_id else "User"
            perm_target = perm.group_id if perm.group_id else perm.user_id
            print(f"     - {perm.permissions} on {perm.entity_id} ({perm_type}: {perm_target})")
        print()
        
        # List group permissions
        print("5. Listing group permissions...")
        group_perms = client.groups.list_permissions(
            project_id=PROJECT_ID,
            group_id=editors_group.ID,
            skip=0,
            limit=100
        )
        print(f"   ✓ {editors_group.name} has {len(group_perms['permissions'])} permission(s)")
        for perm in group_perms['permissions']:
            print(f"     - {perm['permissions']} on {perm['entity_id']}")
        print()
        
        # Get permission details
        print("6. Getting permission details...")
        perm_details = client.permissions.get_permission(
            project_id=PROJECT_ID,
            permission_id=perm1.ID
        )
        print(f"   ✓ Permission ID: {perm_details.ID}")
        print(f"     Entity ID: {perm_details.entity_id}")
        print(f"     Item ID: {perm_details.item_id}")
        print(f"     Permissions: {perm_details.permissions}")
        print(f"     Group ID: {perm_details.group_id}")
        print(f"     User ID: {perm_details.user_id}\n")
        
        # Update permission
        print("7. Updating permission...")
        updated_perm = client.permissions.update(
            project_id=PROJECT_ID,
            permission_id=perm1.ID,
            entity_id=doc1.ID,
            item_id=None,
            permissions="delete"  # Changed from 'write' to 'delete'
        )
        print(f"   ✓ Updated permission: {updated_perm.permissions} (was 'write', now 'delete')\n")
        
        # List permissions with filters
        print("8. Filtering permissions...")
        filtered_perms = client.permissions.list(
            project_id=PROJECT_ID,
            skip=0,
            limit=100,
            group_id=viewers_group.ID,
            entity_id=doc1.ID
        )
        print(f"   ✓ Found {len(filtered_perms)} permission(s) for {viewers_group.name} on {doc1.title}")
        for perm in filtered_perms:
            print(f"     - {perm.permissions}")
        print()
        
    except Exception as e:
        print(f"   ✗ Error: {e}\n")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        print("9. Cleaning up...")
        
        # Delete permissions
        for perm in created_permissions:
            try:
                client.permissions.delete(PROJECT_ID, perm.ID)
                print(f"   ✓ Deleted permission: {perm.ID}")
            except Exception as e:
                print(f"   ✗ Failed to delete permission {perm.ID}: {e}")
        
        # Remove users from groups
        for group in created_groups:
            for user in created_users:
                try:
                    client.groups.remove_user(PROJECT_ID, group.ID, user.ID)
                except:
                    pass
        
        # Delete groups
        for group in created_groups:
            try:
                client.groups.delete(PROJECT_ID, group.ID)
                print(f"   ✓ Deleted group: {group.name}")
            except Exception as e:
                print(f"   ✗ Failed to delete {group.name}: {e}")
        
        # Delete users
        for user in created_users:
            try:
                client.users.delete(PROJECT_ID, user.ID)
                print(f"   ✓ Deleted user: {user.name}")
            except Exception as e:
                print(f"   ✗ Failed to delete {user.name}: {e}")
        
        # Delete external objects
        for obj in created_objects:
            try:
                client.external_objects.delete(PROJECT_ID, obj.ID)
                print(f"   ✓ Deleted object: {obj.title}")
            except Exception as e:
                print(f"   ✗ Failed to delete {obj.title}: {e}")
        print()
    
    print("=== Example completed ===")


if __name__ == "__main__":
    main()


