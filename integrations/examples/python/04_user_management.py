"""
Advanced Example 1: User Management

This example demonstrates:
- Creating users
- Listing users with search and filters
- Getting user details
- Updating users
- Deleting users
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
    """Run user management example."""
    print("=== AuthentityCore: User Management Example ===\n")
    
    # Initialize client
    client = AuthentityCoreClient(
        base_url=BASE_URL,
        project_key=PROJECT_KEY
    )
    print("✓ Client initialized\n")
    
    created_users = []
    
    try:
        # Create users
        print("1. Creating users...")
        user1 = client.users.create(
            project_id=PROJECT_ID,
            name="testuser1@example.com",
            password="SecurePass123!",
            active=True,
            data={
                "status": "active",
                "tier": "premium",
                "department": "engineering"
            }
        )
        created_users.append(user1)
        print(f"   ✓ Created user: {user1.name} (ID: {user1.ID})")
        
        user2 = client.users.create(
            project_id=PROJECT_ID,
            name="testuser2@example.com",
            password="SecurePass123!",
            active=True,
            data={
                "status": "active",
                "tier": "basic",
                "department": "sales"
            }
        )
        created_users.append(user2)
        print(f"   ✓ Created user: {user2.name} (ID: {user2.ID})\n")
        
        # List users with search
        print("2. Searching users...")
        search_results = client.users.list(
            project_id=PROJECT_ID,
            skip=0,
            limit=100,
            search="testuser",
            sort_by="name",
            order="asc"
        )
        print(f"   ✓ Found {len(search_results)} user(s) matching 'testuser'")
        for user in search_results:
            print(f"     - {user.name} (Active: {user.active})")
        print()
        
        # Get user details
        print("3. Getting user details...")
        user_details = client.users.get_user(PROJECT_ID, user1.ID)
        print(f"   ✓ User: {user_details.name}")
        print(f"     ID: {user_details.ID}")
        print(f"     Active: {user_details.active}")
        print(f"     Project ID: {user_details.project_id}")
        print(f"     Created: {user_details.created_at}")
        if user_details.data:
            print(f"     Data: {user_details.data}")
        print()
        
        # Update user
        print("4. Updating user...")
        updated_user = client.users.update(
            project_id=PROJECT_ID,
            user_id=user1.ID,
            active=True,
            data={
                "status": "suspended",
                "tier": "premium",
                "department": "engineering",
                "suspended_reason": "Temporary suspension for review"
            }
        )
        print(f"   ✓ Updated user: {updated_user.name}")
        print(f"     Active: {updated_user.active}")
        print(f"     Data: {updated_user.data}\n")
        
        # List users with filter
        print("5. Filtering users by active status...")
        active_users = client.users.list(
            project_id=PROJECT_ID,
            skip=0,
            limit=100,
            active=True,
            sort_by="created_at",
            order="desc"
        )
        print(f"   ✓ Found {len(active_users)} active user(s)\n")
        
    except Exception as e:
        print(f"   ✗ Error: {e}\n")
    
    finally:
        # Cleanup: Delete created users
        print("6. Cleaning up (deleting test users)...")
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


