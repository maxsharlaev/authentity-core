# Advanced Integration Scenarios

This document provides advanced integration examples for complex AuthentityCore operations.

## Scenario 1: User Management Workflow

### Create User, Add to Group, Assign Permissions

```python
import requests
from uuid import UUID

base_url = "https://your-authentitycore-server.com"
project_key = "your-project-key"
project_id = "660e8400-e29b-41d4-a716-446655440000"

headers = {
    "Authorization": f"Bearer {project_key}",
    "Content-Type": "application/json"
}

# Step 1: Create user
user_response = requests.post(
    f"{base_url}/api/v1/projects/{project_id}/users",
    headers=headers,
    json={
        "name": "newuser@example.com",
        "password": "securepassword123",
        "active": True,
        "data": {
            "status": "active",
            "tier": "premium"
        }
    }
)
user_data = user_response.json()
user_id = user_data["ID"]
print(f"Created user: {user_id}")

# Step 2: Create group (if doesn't exist)
group_response = requests.post(
    f"{base_url}/api/v1/projects/{project_id}/groups",
    headers=headers,
    json={
        "name": "Editors",
        "active": True
    }
)
group_data = group_response.json()
group_id = group_data["ID"]
print(f"Created/using group: {group_id}")

# Step 3: Add user to group
requests.post(
    f"{base_url}/api/v1/projects/{project_id}/groups/{group_id}/users/{user_id}",
    headers=headers
)
print("User added to group")

# Step 4: Create external object
object_response = requests.post(
    f"{base_url}/api/v1/projects/{project_id}/external-objects",
    headers=headers,
    json={
        "title": "Document Collection",
        "data": {
            "type": "collection",
            "category": "documents"
        }
    }
)
object_data = object_response.json()
entity_id = object_data["ID"]
print(f"Created external object: {entity_id}")

# Step 5: Assign permission to group
permission_response = requests.post(
    f"{base_url}/api/v1/projects/{project_id}/permissions",
    headers=headers,
    json={
        "entity_id": entity_id,
        "item_id": None,
        "permissions": "write",
        "group_id": group_id
    }
)
print("Permission assigned to group")
```

## Scenario 2: Batch Permission Checks

```python
import requests
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict

def check_permission_batch(
    base_url: str,
    user_token: str,
    checks: List[Dict]
) -> List[Dict]:
    """Check multiple permissions in parallel."""
    
    def check_one(check_data: Dict) -> Dict:
        response = requests.post(
            f"{base_url}/api/v1/permissions/check",
            headers={"Authorization": f"Bearer {user_token}"},
            json=check_data
        )
        response.raise_for_status()
        return response.json()
    
    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(check_one, checks))
    
    return results

# Usage
user_token = "your-user-token"
checks = [
    {
        "entity_id": "550e8400-e29b-41d4-a716-446655440000",
        "item_id": "doc-1",
        "required_permission": "read"
    },
    {
        "entity_id": "550e8400-e29b-41d4-a716-446655440000",
        "item_id": "doc-2",
        "required_permission": "write"
    },
    {
        "entity_id": "660e8400-e29b-41d4-a716-446655440000",
        "item_id": None,
        "required_permission": "delete"
    }
]

results = check_permission_batch(base_url, user_token, checks)
for result in results:
    print(f"Permission check: {result['has_permission']}")
```

## Scenario 3: Paginated List Operations

```python
import requests
from typing import List, Dict, Optional

def get_all_users(
    base_url: str,
    project_key: str,
    project_id: str,
    search: Optional[str] = None
) -> List[Dict]:
    """Get all users with pagination."""
    headers = {
        "Authorization": f"Bearer {project_key}",
        "Content-Type": "application/json"
    }
    
    all_users = []
    skip = 0
    limit = 100
    
    while True:
        params = {
            "skip": skip,
            "limit": limit
        }
        if search:
            params["search"] = search
        
        response = requests.get(
            f"{base_url}/api/v1/projects/{project_id}/users",
            headers=headers,
            params=params
        )
        response.raise_for_status()
        
        users = response.json()
        if not users:
            break
        
        all_users.extend(users)
        
        if len(users) < limit:
            break
        
        skip += limit
    
    return all_users

# Usage
users = get_all_users(
    base_url="https://your-sso-server.com",
    project_key="your-project-key",
    project_id="660e8400-e29b-41d4-a716-446655440000",
    search="example.com"
)

print(f"Found {len(users)} users")
```

## Scenario 4: Permission Management Workflow

```python
import requests
from typing import Optional

class PermissionManager:
    def __init__(self, base_url: str, project_key: str, project_id: str):
        self.base_url = base_url
        self.project_key = project_key
        self.project_id = project_id
        self.headers = {
            "Authorization": f"Bearer {project_key}",
            "Content-Type": "application/json"
        }
    
    def assign_user_permission(
        self,
        user_id: str,
        entity_id: str,
        permission: str,
        item_id: Optional[str] = None
    ) -> dict:
        """Assign permission to user."""
        response = requests.post(
            f"{self.base_url}/api/v1/projects/{self.project_id}/permissions",
            headers=self.headers,
            json={
                "entity_id": entity_id,
                "item_id": item_id,
                "permissions": permission,
                "user_id": user_id
            }
        )
        response.raise_for_status()
        return response.json()
    
    def assign_group_permission(
        self,
        group_id: str,
        entity_id: str,
        permission: str,
        item_id: Optional[str] = None
    ) -> dict:
        """Assign permission to group."""
        response = requests.post(
            f"{self.base_url}/api/v1/projects/{self.project_id}/permissions",
            headers=self.headers,
            json={
                "entity_id": entity_id,
                "item_id": item_id,
                "permissions": permission,
                "group_id": group_id
            }
        )
        response.raise_for_status()
        return response.json()
    
    def list_permissions(
        self,
        user_id: Optional[str] = None,
        group_id: Optional[str] = None,
        entity_id: Optional[str] = None
    ) -> List[dict]:
        """List permissions with filters."""
        params = {}
        if user_id:
            params["user_id"] = user_id
        if group_id:
            params["group_id"] = group_id
        if entity_id:
            params["entity_id"] = entity_id
        
        all_permissions = []
        skip = 0
        limit = 100
        
        while True:
            params["skip"] = skip
            params["limit"] = limit
            
            response = requests.get(
                f"{self.base_url}/api/v1/projects/{self.project_id}/permissions",
                headers=self.headers,
                params=params
            )
            response.raise_for_status()
            
            permissions = response.json()
            if not permissions:
                break
            
            all_permissions.extend(permissions)
            
            if len(permissions) < limit:
                break
            
            skip += limit
        
        return all_permissions
    
    def edit_permission(
        self,
        permission_id: str,
        entity_id: str,
        permission: str,
        item_id: Optional[str] = None
    ) -> dict:
        """Edit/Update permission."""
        response = requests.put(
            f"{self.base_url}/api/v1/projects/{self.project_id}/permissions/{permission_id}",
            headers=self.headers,
            json={
                "entity_id": entity_id,
                "item_id": item_id,
                "permissions": permission
            }
        )
        response.raise_for_status()
        return response.json()
    
    def revoke_permission(self, permission_id: str):
        """Revoke permission."""
        response = requests.delete(
            f"{self.base_url}/api/v1/projects/{self.project_id}/permissions/{permission_id}",
            headers=self.headers
        )
        response.raise_for_status()

# Usage
manager = PermissionManager(
    base_url="https://your-sso-server.com",
    project_key="your-project-key",
    project_id="660e8400-e29b-41d4-a716-446655440000"
)

# Assign permissions
manager.assign_user_permission(
    user_id="550e8400-e29b-41d4-a716-446655440000",
    entity_id="770e8400-e29b-41d4-a716-446655440000",
    permission="write"
)

# List all permissions for a user
user_permissions = manager.list_permissions(
    user_id="550e8400-e29b-41d4-a716-446655440000"
)
print(f"User has {len(user_permissions)} permissions")

# Edit permission
updated_perm = manager.edit_permission(
    permission_id=user_permissions[0]["ID"],
    entity_id="770e8400-e29b-41d4-a716-446655440000",
    permission="delete",
    item_id="document-456"
)
print(f"Updated permission: {updated_perm['permissions']}")
```

## Scenario 5: Token Refresh Pattern

```python
import requests
from datetime import datetime, timedelta
from typing import Optional

class TokenManager:
    def __init__(self, base_url: str, project_secret: str):
        self.base_url = base_url
        self.project_secret = project_secret
        self.token: Optional[str] = None
        self.expires_at: Optional[datetime] = None
    
    def login(self, username: str, password: str):
        """Login and store token with expiration."""
        response = requests.post(
            f"{self.base_url}/api/v1/auth/login",
            json={
                "username": username,
                "password": password,
                "project_secret": self.project_secret
            }
        )
        response.raise_for_status()
        data = response.json()
        self.token = data["token"]
        self.expires_at = datetime.fromisoformat(data["expires_at"].replace("Z", "+00:00"))
    
    def is_token_valid(self) -> bool:
        """Check if token is still valid (with 5 minute buffer)."""
        if not self.token or not self.expires_at:
            return False
        buffer = timedelta(minutes=5)
        return datetime.now(self.expires_at.tzinfo) < (self.expires_at - buffer)
    
    def ensure_valid_token(self, username: str, password: str):
        """Ensure token is valid, refresh if needed."""
        if not self.is_token_valid():
            self.login(username, password)
    
    def get_headers(self) -> dict:
        """Get authorization headers."""
        if not self.token:
            raise ValueError("Not logged in")
        return {"Authorization": f"Bearer {self.token}"}

# Usage
token_manager = TokenManager(
    base_url="https://your-sso-server.com",
    project_secret="your-project-secret"
)

token_manager.login("user@example.com", "password123")

# Before each request, ensure token is valid
token_manager.ensure_valid_token("user@example.com", "password123")

response = requests.get(
    f"{token_manager.base_url}/api/v1/auth/me",
    headers=token_manager.get_headers()
)
```

## Scenario 6: Error Handling and Retry Logic

```python
import requests
from time import sleep
from typing import Callable, Any

def retry_request(
    func: Callable,
    max_retries: int = 3,
    backoff_factor: float = 1.0
) -> Any:
    """Retry request with exponential backoff."""
    for attempt in range(max_retries):
        try:
            return func()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code in [429, 500, 502, 503, 504]:
                if attempt < max_retries - 1:
                    wait_time = backoff_factor * (2 ** attempt)
                    sleep(wait_time)
                    continue
            raise
        except requests.exceptions.RequestException as e:
            if attempt < max_retries - 1:
            wait_time = backoff_factor * (2 ** attempt)
            sleep(wait_time)
            continue
        raise
    
    raise Exception("Max retries exceeded")

# Usage
def make_request():
    return requests.get(
        "https://your-sso-server.com/api/v1/auth/me",
        headers={"Authorization": f"Bearer {user_token}"}
    )

try:
    response = retry_request(make_request, max_retries=3)
    response.raise_for_status()
    print(response.json())
except requests.exceptions.HTTPError as e:
    print(f"HTTP Error: {e.response.status_code} - {e.response.text}")
except Exception as e:
    print(f"Error: {e}")
```

## Next Steps

- Review the [API Reference](../api-reference.md) for complete endpoint details
- Check out the [Python SDK](../python/README.md) for a more convenient integration
- See [Basic Integration](basic-integration.md) for simpler examples

