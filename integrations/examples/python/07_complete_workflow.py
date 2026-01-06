"""
Advanced Example 4: Complete Workflow

This example demonstrates a complete workflow:
1. Create users and groups
2. Assign users to groups
3. Create external objects
4. Assign permissions to groups and users
5. Verify permissions
6. Cleanup

This is a comprehensive example showing real-world usage.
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
PROJECT_SECRET = UUID(os.getenv("PROJECT_SECRET"))
PROJECT_ID = UUID(os.getenv("PROJECT_ID"))
USERNAME = os.getenv("USERNAME")
PASSWORD = os.getenv("PASSWORD")


def main():
    """Run complete workflow example."""
    print("=== AuthentityCore: Complete Workflow Example ===\n")
    
    # Initialize client
    client = AuthentityCoreClient(
        base_url=BASE_URL,
        project_key=PROJECT_KEY
    )
    print("✓ Client initialized\n")
    
    # Track created resources for cleanup
    created_users = []
    created_groups = []
    created_objects = []
    created_permissions = []
    
    try:
        # ============================================
        # STEP 1: Create Users
        # ============================================
        print("STEP 1: Creating users...")
        editor_user = client.users.create(
            project_id=PROJECT_ID,
            name="editor@workflow.example.com",
            password="SecurePass123!",
            active=True,
            data={
                "role": "editor",
                "department": "content",
                "tier": "professional"
            }
        )
        created_users.append(editor_user)
        print(f"   ✓ Created editor: {editor_user.name}")
        
        viewer_user = client.users.create(
            project_id=PROJECT_ID,
            name="viewer@workflow.example.com",
            password="SecurePass123!",
            active=True,
            data={
                "role": "viewer",
                "department": "marketing",
                "tier": "basic"
            }
        )
        created_users.append(viewer_user)
        print(f"   ✓ Created viewer: {viewer_user.name}\n")
        
        # ============================================
        # STEP 2: Create Groups
        # ============================================
        print("STEP 2: Creating groups...")
        editors_group = client.groups.create(
            project_id=PROJECT_ID,
            name="Content Editors",
            active=True
        )
        created_groups.append(editors_group)
        print(f"   ✓ Created group: {editors_group.name}")
        
        viewers_group = client.groups.create(
            project_id=PROJECT_ID,
            name="Content Viewers",
            active=True
        )
        created_groups.append(viewers_group)
        print(f"   ✓ Created group: {viewers_group.name}\n")
        
        # ============================================
        # STEP 3: Assign Users to Groups
        # ============================================
        print("STEP 3: Assigning users to groups...")
        client.groups.add_user(PROJECT_ID, editors_group.ID, editor_user.ID)
        print(f"   ✓ Added {editor_user.name} to {editors_group.name}")
        
        client.groups.add_user(PROJECT_ID, viewers_group.ID, viewer_user.ID)
        print(f"   ✓ Added {viewer_user.name} to {viewers_group.name}\n")
        
        # ============================================
        # STEP 4: Create External Objects
        # ============================================
        print("STEP 4: Creating external objects...")
        blog_collection = client.external_objects.create(
            project_id=PROJECT_ID,
            title="Blog Posts Collection",
            data={
                "type": "collection",
                "category": "blog",
                "description": "Main blog posts collection"
            }
        )
        created_objects.append(blog_collection)
        print(f"   ✓ Created: {blog_collection.title}")
        
        docs_collection = client.external_objects.create(
            project_id=PROJECT_ID,
            title="Documentation Collection",
            data={
                "type": "collection",
                "category": "docs",
                "description": "Technical documentation"
            }
        )
        created_objects.append(docs_collection)
        print(f"   ✓ Created: {docs_collection.title}\n")
        
        # ============================================
        # STEP 5: Assign Permissions
        # ============================================
        print("STEP 5: Assigning permissions...")
        
        # Editors get write permission on blog collection
        perm1 = client.permissions.create(
            project_id=PROJECT_ID,
            entity_id=blog_collection.ID,
            item_id=None,
            permissions="write",
            group_id=editors_group.ID
        )
        created_permissions.append(perm1)
        print(f"   ✓ Assigned 'write' to {editors_group.name} on {blog_collection.title}")
        
        # Viewers get read permission on blog collection
        perm2 = client.permissions.create(
            project_id=PROJECT_ID,
            entity_id=blog_collection.ID,
            item_id=None,
            permissions="read",
            group_id=viewers_group.ID
        )
        created_permissions.append(perm2)
        print(f"   ✓ Assigned 'read' to {viewers_group.name} on {blog_collection.title}")
        
        # Viewers get read permission on docs collection
        perm3 = client.permissions.create(
            project_id=PROJECT_ID,
            entity_id=docs_collection.ID,
            item_id=None,
            permissions="read",
            group_id=viewers_group.ID
        )
        created_permissions.append(perm3)
        print(f"   ✓ Assigned 'read' to {viewers_group.name} on {docs_collection.title}")
        
        # Editor gets specific delete permission on a blog post
        perm4 = client.permissions.create(
            project_id=PROJECT_ID,
            entity_id=blog_collection.ID,
            item_id="blog-post-123",
            permissions="delete",
            user_id=editor_user.ID
        )
        created_permissions.append(perm4)
        print(f"   ✓ Assigned 'delete' to {editor_user.name} on specific blog post\n")
        
        # ============================================
        # STEP 6: Verify Setup
        # ============================================
        print("STEP 6: Verifying setup...")
        
        # List all permissions
        all_perms = client.permissions.list(
            project_id=PROJECT_ID,
            skip=0,
            limit=100
        )
        print(f"   ✓ Total permissions created: {len(all_perms)}")
        
        # List group members
        editors_members = client.groups.list_users(
            project_id=PROJECT_ID,
            group_id=editors_group.ID,
            skip=0,
            limit=100
        )
        print(f"   ✓ {editors_group.name} has {len(editors_members)} member(s)")
        
        viewers_members = client.groups.list_users(
            project_id=PROJECT_ID,
            group_id=viewers_group.ID,
            skip=0,
            limit=100
        )
        print(f"   ✓ {viewers_group.name} has {len(viewers_members)} member(s)\n")
        
        # ============================================
        # STEP 7: Test User Login and Permission Check
        # ============================================
        print("STEP 7: Testing user login and permission check...")
        
        # Login as editor user
        user_client = client.login(
            username=editor_user.name,
            password="SecurePass123!",
            project_secret=PROJECT_SECRET
        )
        print(f"   ✓ Logged in as {editor_user.name}")
        
        # Get user permissions
        user_perms = user_client.permissions.get_user_permissions()
        print(f"   ✓ User has {len(user_perms['permissions'])} permission(s)")
        for perm in user_perms['permissions']:
            print(f"     - {perm['permissions']} on {perm['entity_id']}")
        print()
        
        # Logout
        user_client.auth.logout()
        print("   ✓ Logged out\n")
        
        # ============================================
        # STEP 8: Summary
        # ============================================
        print("STEP 8: Summary...")
        print(f"   ✓ Created {len(created_users)} user(s)")
        print(f"   ✓ Created {len(created_groups)} group(s)")
        print(f"   ✓ Created {len(created_objects)} external object(s)")
        print(f"   ✓ Created {len(created_permissions)} permission(s)\n")
        
    except Exception as e:
        print(f"   ✗ Error: {e}\n")
        import traceback
        traceback.print_exc()
    
    finally:
        # ============================================
        # CLEANUP
        # ============================================
        print("CLEANUP: Removing all created resources...")
        
        # Delete permissions
        for perm in created_permissions:
            try:
                client.permissions.delete(PROJECT_ID, perm.ID)
            except:
                pass
        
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
            except:
                pass
        
        # Delete users
        for user in created_users:
            try:
                client.users.delete(PROJECT_ID, user.ID)
                print(f"   ✓ Deleted user: {user.name}")
            except:
                pass
        
        # Delete external objects
        for obj in created_objects:
            try:
                client.external_objects.delete(PROJECT_ID, obj.ID)
                print(f"   ✓ Deleted object: {obj.title}")
            except:
                pass
        
        print("\n✓ Cleanup completed")
    
    print("\n=== Example completed ===")


if __name__ == "__main__":
    main()

