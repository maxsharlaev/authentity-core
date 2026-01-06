"""
Simple Example 2: Permission Checking

This example demonstrates:
- Checking user permissions
- Getting all user permissions
- Filtering permissions by entity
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
USERNAME = os.getenv("USERNAME")
PASSWORD = os.getenv("PASSWORD")


def main():
    """Run permission checking example."""
    print("=== AuthentityCore: Permission Checking Example ===\n")
    
    # Login to get user token
    print("1. Logging in...")
    client = AuthentityCoreClient(
        base_url=BASE_URL,
        project_key=PROJECT_KEY
    )
    
    try:
        user_client = client.login(
            username=USERNAME,
            password=PASSWORD,
            project_secret=PROJECT_SECRET
        )
        print(f"   ✓ Logged in as {USERNAME}\n")
    except Exception as e:
        print(f"   ✗ Login failed: {e}\n")
        return
    
    # Get all user permissions
    print("2. Getting all user permissions...")
    try:
        permissions = user_client.permissions.get_user_permissions()
        print(f"   ✓ User has {len(permissions['permissions'])} permission(s)")
        
        if permissions['permissions']:
            print("\n   Permissions breakdown:")
            for perm in permissions['permissions']:
                print(f"     - Entity: {perm['entity_id']}")
                print(f"       Item: {perm.get('item_id', 'N/A')}")
                print(f"       Permissions: {perm['permissions']}")
                print()
        else:
            print("   ℹ No permissions found\n")
    except Exception as e:
        print(f"   ✗ Failed to get permissions: {e}\n")
    
    # Check specific permission (if you have entity_id)
    print("3. Checking specific permission...")
    try:
        # Example entity ID - replace with actual entity from your system
        # entity_id = UUID("550e8400-e29b-41d4-a716-446655440000")
        # item_id = "document-123"
        
        # Uncomment and modify these lines to test specific permission check:
        # has_write = user_client.permissions.check(
        #     entity_id=entity_id,
        #     item_id=item_id,
        #     required_permission="write"
        # )
        # print(f"   ✓ Has write permission: {has_write}")
        
        print("   ℹ Skipped (no entity_id provided in example)")
        print("   To test, uncomment permission check code and provide entity_id\n")
    except Exception as e:
        print(f"   ✗ Permission check failed: {e}\n")
    
    # Get permissions filtered by entity
    print("4. Getting permissions for specific entity...")
    try:
        # Example - uncomment and modify:
        # entity_id = UUID("550e8400-e29b-41d4-a716-446655440000")
        # entity_perms = user_client.permissions.get_user_permissions(entity_id=entity_id)
        # print(f"   ✓ Found {len(entity_perms['permissions'])} permission(s) for entity")
        
        print("   ℹ Skipped (no entity_id provided in example)")
        print("   To test, uncomment code and provide entity_id\n")
    except Exception as e:
        print(f"   ✗ Failed: {e}\n")
    
    print("=== Example completed ===")


if __name__ == "__main__":
    main()


