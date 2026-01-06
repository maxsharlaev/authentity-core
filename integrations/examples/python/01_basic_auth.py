"""
Simple Example 1: Basic Authentication and User Info

This example demonstrates:
- User login
- Getting current user information
- Getting user projects
- Logout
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
    """Run basic authentication example."""
    print("=== AuthentityCore: Basic Authentication Example ===\n")
    
    # Initialize client with project key
    print("1. Initializing client with project key...")
    client = AuthentityCoreClient(
        base_url=BASE_URL,
        project_key=PROJECT_KEY
    )
    print(f"   ✓ Client initialized for {BASE_URL}\n")
    
    # Login
    print("2. Logging in user...")
    try:
        user_client = client.login(
            username=USERNAME,
            password=PASSWORD,
            project_secret=PROJECT_SECRET
        )
        print(f"   ✓ Successfully logged in as {USERNAME}\n")
    except Exception as e:
        print(f"   ✗ Login failed: {e}\n")
        return
    
    # Get current user info
    print("3. Getting current user information...")
    try:
        user = user_client.auth.get_current_user()
        print(f"   ✓ User ID: {user.ID}")
        print(f"   ✓ Username: {user.name}")
        print(f"   ✓ Active: {user.active}")
        print(f"   ✓ Project ID: {user.project_id}")
        if user.data:
            print(f"   ✓ User data: {user.data}")
        print()
    except Exception as e:
        print(f"   ✗ Failed to get user info: {e}\n")
    
    # Get user projects
    print("4. Getting user projects...")
    try:
        projects = user_client.auth.get_user_projects()
        print(f"   ✓ User has access to {len(projects)} project(s)")
        for project in projects:
            print(f"     - {project.title} (ID: {project.ID})")
        print()
    except Exception as e:
        print(f"   ✗ Failed to get projects: {e}\n")
    
    # Logout
    print("5. Logging out...")
    try:
        user_client.auth.logout()
        print("   ✓ Successfully logged out\n")
    except Exception as e:
        print(f"   ✗ Logout failed: {e}\n")
    
    print("=== Example completed ===")


if __name__ == "__main__":
    main()


