"""
Simple Example 3: Listing Resources

This example demonstrates:
- Listing users with pagination and search
- Listing groups with filtering
- Listing external objects
- Using pagination, search, and sorting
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
    """Run resource listing example."""
    print("=== AuthentityCore: Resource Listing Example ===\n")
    
    # Initialize client
    print("1. Initializing client...")
    client = AuthentityCoreClient(
        base_url=BASE_URL,
        project_key=PROJECT_KEY
    )
    print(f"   ✓ Client initialized\n")
    
    # List users
    print("2. Listing users...")
    try:
        users = client.users.list(
            project_id=PROJECT_ID,
            skip=0,
            limit=10,
            search=None,  # Can search by name
            active=None,  # Can filter by active status
            sort_by="name",
            order="asc"
        )
        print(f"   ✓ Found {len(users)} user(s)")
        for user in users[:5]:  # Show first 5
            print(f"     - {user.name} (ID: {user.ID}, Active: {user.active})")
        if len(users) > 5:
            print(f"     ... and {len(users) - 5} more")
        print()
    except Exception as e:
        print(f"   ✗ Failed to list users: {e}\n")
    
    # List groups
    print("3. Listing groups...")
    try:
        groups = client.groups.list(
            project_id=PROJECT_ID,
            skip=0,
            limit=10,
            search=None,  # Can search by name
            active=True,  # Filter only active groups
            sort_by="name",
            order="asc"
        )
        print(f"   ✓ Found {len(groups)} group(s)")
        for group in groups:
            print(f"     - {group.name} (ID: {group.ID}, Active: {group.active})")
        print()
    except Exception as e:
        print(f"   ✗ Failed to list groups: {e}\n")
    
    # List external objects
    print("4. Listing external objects...")
    try:
        objects = client.external_objects.list(
            project_id=PROJECT_ID,
            skip=0,
            limit=10,
            search=None,  # Can search by title
            sort_by="title",
            order="asc"
        )
        print(f"   ✓ Found {len(objects)} external object(s)")
        for obj in objects:
            print(f"     - {obj.title} (ID: {obj.ID})")
            if obj.data:
                print(f"       Data: {obj.data}")
        print()
    except Exception as e:
        print(f"   ✗ Failed to list external objects: {e}\n")
    
    # Example: Pagination
    print("5. Pagination example (fetching all users)...")
    try:
        all_users = []
        skip = 0
        limit = 50
        
        while True:
            batch = client.users.list(
                project_id=PROJECT_ID,
                skip=skip,
                limit=limit
            )
            
            if not batch:
                break
            
            all_users.extend(batch)
            
            if len(batch) < limit:
                break
            
            skip += limit
            print(f"   Fetched {len(all_users)} users so far...")
        
        print(f"   ✓ Total users: {len(all_users)}\n")
    except Exception as e:
        print(f"   ✗ Pagination failed: {e}\n")
    
    print("=== Example completed ===")


if __name__ == "__main__":
    main()


