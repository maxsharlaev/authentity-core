"""
Advanced Example 2: Group Management

This example demonstrates:
- Creating groups
- Adding users to groups
- Listing group members
- Removing users from groups
- Updating groups
- Deleting groups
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
    """Run group management example."""
    print("=== AuthentityCore: Group Management Example ===\n")
    
    # Initialize client
    client = AuthentityCoreClient(
        base_url=BASE_URL,
        project_key=PROJECT_KEY
    )
    print("✓ Client initialized\n")
    
    created_groups = []
    created_users = []
    
    try:
        # Create test users
        print("1. Creating test users...")
        user1 = client.users.create(
            project_id=PROJECT_ID,
            name="groupuser1@example.com",
            password="SecurePass123!",
            active=True
        )
        created_users.append(user1)
        print(f"   ✓ Created user: {user1.name}")
        
        user2 = client.users.create(
            project_id=PROJECT_ID,
            name="groupuser2@example.com",
            password="SecurePass123!",
            active=True
        )
        created_users.append(user2)
        print(f"   ✓ Created user: {user2.name}\n")
        
        # Create groups
        print("2. Creating groups...")
        editors_group = client.groups.create(
            project_id=PROJECT_ID,
            name="Editors",
            active=True
        )
        created_groups.append(editors_group)
        print(f"   ✓ Created group: {editors_group.name} (ID: {editors_group.ID})")
        
        viewers_group = client.groups.create(
            project_id=PROJECT_ID,
            name="Viewers",
            active=True
        )
        created_groups.append(viewers_group)
        print(f"   ✓ Created group: {viewers_group.name} (ID: {viewers_group.ID})\n")
        
        # Add users to groups
        print("3. Adding users to groups...")
        client.groups.add_user(PROJECT_ID, editors_group.ID, user1.ID)
        print(f"   ✓ Added {user1.name} to {editors_group.name}")
        
        client.groups.add_user(PROJECT_ID, viewers_group.ID, user1.ID)
        print(f"   ✓ Added {user1.name} to {viewers_group.name}")
        
        client.groups.add_user(PROJECT_ID, viewers_group.ID, user2.ID)
        print(f"   ✓ Added {user2.name} to {viewers_group.name}\n")
        
        # List group members
        print("4. Listing group members...")
        editors_members = client.groups.list_users(
            project_id=PROJECT_ID,
            group_id=editors_group.ID,
            skip=0,
            limit=100
        )
        print(f"   ✓ {editors_group.name} has {len(editors_members)} member(s):")
        for member in editors_members:
            print(f"     - {member.name} (ID: {member.ID})")
        print()
        
        viewers_members = client.groups.list_users(
            project_id=PROJECT_ID,
            group_id=viewers_group.ID,
            skip=0,
            limit=100
        )
        print(f"   ✓ {viewers_group.name} has {len(viewers_members)} member(s):")
        for member in viewers_members:
            print(f"     - {member.name} (ID: {member.ID})")
        print()
        
        # Get group details
        print("5. Getting group details...")
        group_details = client.groups.get_group(PROJECT_ID, editors_group.ID)
        print(f"   ✓ Group: {group_details.name}")
        print(f"     ID: {group_details.ID}")
        print(f"     Active: {group_details.active}")
        print(f"     Created: {group_details.created_at}\n")
        
        # Update group
        print("6. Updating group...")
        updated_group = client.groups.update(
            project_id=PROJECT_ID,
            group_id=editors_group.ID,
            name="Senior Editors",
            active=True
        )
        print(f"   ✓ Updated group: {updated_group.name} (Active: {updated_group.active})\n")
        
        # List all groups
        print("7. Listing all groups...")
        all_groups = client.groups.list(
            project_id=PROJECT_ID,
            skip=0,
            limit=100,
            active=True,
            sort_by="name",
            order="asc"
        )
        print(f"   ✓ Found {len(all_groups)} group(s)")
        for group in all_groups:
            print(f"     - {group.name} (ID: {group.ID}, Active: {group.active})")
        print()
        
        # Remove user from group
        print("8. Removing user from group...")
        client.groups.remove_user(PROJECT_ID, viewers_group.ID, user1.ID)
        print(f"   ✓ Removed {user1.name} from {viewers_group.name}")
        
        # Verify removal
        updated_members = client.groups.list_users(
            project_id=PROJECT_ID,
            group_id=viewers_group.ID,
            skip=0,
            limit=100
        )
        print(f"   ✓ {viewers_group.name} now has {len(updated_members)} member(s)\n")
        
    except Exception as e:
        print(f"   ✗ Error: {e}\n")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        print("9. Cleaning up...")
        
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
        print()
    
    print("=== Example completed ===")


if __name__ == "__main__":
    main()


