# Basic Integration Examples

This document provides basic integration examples for common AuthentityCore operations.

## Prerequisites

- Project key (obtained from system administrator)
- Base URL of AuthentityCore server
- User credentials for testing

## Example 1: User Login and Permission Check

### Step 1: Authenticate User

```python
import requests

base_url = "https://your-authentitycore-server.com"
project_secret = "your-project-secret-key"

# Login
login_response = requests.post(
    f"{base_url}/api/v1/auth/login",
    json={
        "username": "user@example.com",
        "password": "password123",
        "project_secret": project_secret
    }
)

login_data = login_response.json()
user_token = login_data["token"]
print(f"User token: {user_token}")
print(f"Expires at: {login_data['expires_at']}")
```

### Step 2: Get User Information

```python
# Get current user info
user_response = requests.get(
    f"{base_url}/api/v1/auth/me",
    headers={"Authorization": f"Bearer {user_token}"}
)

user_data = user_response.json()
print(f"User: {user_data['name']}")
print(f"Project: {user_data['project_title']}")
print(f"User data: {user_data.get('data')}")
```

### Step 3: Check Permission

```python
# Check if user has write permission for a document
entity_id = "550e8400-e29b-41d4-a716-446655440000"
item_id = "document-123"

permission_response = requests.post(
    f"{base_url}/api/v1/permissions/check",
    headers={"Authorization": f"Bearer {user_token}"},
    json={
        "entity_id": entity_id,
        "item_id": item_id,
        "required_permission": "write"
    }
)

permission_data = permission_response.json()
if permission_data["has_permission"]:
    print("User has write permission")
else:
    print("User does not have write permission")
```

### Step 4: Get All User Permissions

```python
# Get all permissions for current user
permissions_response = requests.get(
    f"{base_url}/api/v1/permissions/me",
    headers={"Authorization": f"Bearer {user_token}"}
)

permissions_data = permissions_response.json()
print(f"User has {len(permissions_data['permissions'])} permissions")

for perm in permissions_data["permissions"]:
    print(f"  - {perm['permission']} on {perm['entity_id']} (via {perm['type']})")
```

### Step 5: Logout

```python
# Logout
logout_response = requests.post(
    f"{base_url}/api/v1/auth/logout",
    headers={"Authorization": f"Bearer {user_token}"}
)

print("User logged out successfully")
```

## Example 2: Complete Python Script

```python
#!/usr/bin/env python3
"""
Basic AuthentityCore integration example.
"""
import requests
from typing import Optional

class AuthentityCoreClient:
    def __init__(self, base_url: str, project_secret: str):
        self.base_url = base_url
        self.project_secret = project_secret
        self.user_token: Optional[str] = None

    def login(self, username: str, password: str) -> dict:
        """Login and store user token."""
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
        self.user_token = data["token"]
        return data

    def get_current_user(self) -> dict:
        """Get current user information."""
        if not self.user_token:
            raise ValueError("Not logged in")
        
        response = requests.get(
            f"{self.base_url}/api/v1/auth/me",
            headers={"Authorization": f"Bearer {self.user_token}"}
        )
        response.raise_for_status()
        return response.json()

    def check_permission(
        self,
        entity_id: str,
        item_id: Optional[str],
        required_permission: str
    ) -> bool:
        """Check if user has required permission."""
        if not self.user_token:
            raise ValueError("Not logged in")
        
        response = requests.post(
            f"{self.base_url}/api/v1/permissions/check",
            headers={"Authorization": f"Bearer {self.user_token}"},
            json={
                "entity_id": entity_id,
                "item_id": item_id,
                "required_permission": required_permission
            }
        )
        response.raise_for_status()
        return response.json()["has_permission"]

    def logout(self):
        """Logout and clear user token."""
        if not self.user_token:
            return
        
        requests.post(
            f"{self.base_url}/api/v1/auth/logout",
            headers={"Authorization": f"Bearer {self.user_token}"}
        )
        self.user_token = None


# Usage
if __name__ == "__main__":
    client = AuthentityCoreClient(
        base_url="https://your-sso-server.com",
        project_secret="your-project-secret-key"
    )

    # Login
    client.login("user@example.com", "password123")
    print("Logged in successfully")

    # Get user info
    user = client.get_current_user()
    print(f"User: {user['name']}")

    # Check permission
    has_write = client.check_permission(
        entity_id="550e8400-e29b-41d4-a716-446655440000",
        item_id="document-123",
        required_permission="write"
    )
    print(f"Has write permission: {has_write}")

    # Logout
    client.logout()
    print("Logged out")
```

## Example 3: JavaScript/TypeScript

```typescript
class AuthentityCoreClient {
  private baseUrl: string;
  private projectSecret: string;
  private userToken: string | null = null;

  constructor(baseUrl: string, projectSecret: string) {
    this.baseUrl = baseUrl;
    this.projectSecret = projectSecret;
  }

  async login(username: string, password: string): Promise<void> {
    const response = await fetch(`${this.baseUrl}/api/v1/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username,
        password,
        project_secret: this.projectSecret
      })
    });

    if (!response.ok) {
      throw new Error(`Login failed: ${response.statusText}`);
    }

    const data = await response.json();
    this.userToken = data.token;
  }

  async getCurrentUser(): Promise<any> {
    if (!this.userToken) {
      throw new Error('Not logged in');
    }

    const response = await fetch(`${this.baseUrl}/api/v1/auth/me`, {
      headers: {
        'Authorization': `Bearer ${this.userToken}`
      }
    });

    if (!response.ok) {
      throw new Error(`Failed to get user: ${response.statusText}`);
    }

    return response.json();
  }

  async checkPermission(
    entityId: string,
    itemId: string | null,
    requiredPermission: string
  ): Promise<boolean> {
    if (!this.userToken) {
      throw new Error('Not logged in');
    }

    const response = await fetch(`${this.baseUrl}/api/v1/permissions/check`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.userToken}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        entity_id: entityId,
        item_id: itemId,
        required_permission: requiredPermission
      })
    });

    if (!response.ok) {
      throw new Error(`Permission check failed: ${response.statusText}`);
    }

    const data = await response.json();
    return data.has_permission;
  }

  async logout(): Promise<void> {
    if (!this.userToken) {
      return;
    }

    await fetch(`${this.baseUrl}/api/v1/auth/logout`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.userToken}`
      }
    });

    this.userToken = null;
  }
}

// Usage
const client = new AuthentityCoreClient(
  'https://your-sso-server.com',
  'your-project-secret-key'
);

(async () => {
  try {
    await client.login('user@example.com', 'password123');
    console.log('Logged in successfully');

    const user = await client.getCurrentUser();
    console.log(`User: ${user.name}`);

    const hasWrite = await client.checkPermission(
      '550e8400-e29b-41d4-a716-446655440000',
      'document-123',
      'write'
    );
    console.log(`Has write permission: ${hasWrite}`);

    await client.logout();
    console.log('Logged out');
  } catch (error) {
    console.error('Error:', error);
  }
})();
```

## Example 4: cURL Commands

```bash
# Set variables
BASE_URL="https://your-sso-server.com"
PROJECT_SECRET="your-project-secret-key"
USERNAME="user@example.com"
PASSWORD="password123"

# Login
LOGIN_RESPONSE=$(curl -s -X POST "${BASE_URL}/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d "{
    \"username\": \"${USERNAME}\",
    \"password\": \"${PASSWORD}\",
    \"project_secret\": \"${PROJECT_SECRET}\"
  }")

USER_TOKEN=$(echo $LOGIN_RESPONSE | jq -r '.token')
echo "User token: $USER_TOKEN"

# Get user info
curl -s -X GET "${BASE_URL}/api/v1/auth/me" \
  -H "Authorization: Bearer ${USER_TOKEN}" | jq

# Check permission
curl -s -X POST "${BASE_URL}/api/v1/permissions/check" \
  -H "Authorization: Bearer ${USER_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "entity_id": "550e8400-e29b-41d4-a716-446655440000",
    "item_id": "document-123",
    "required_permission": "write"
  }' | jq

# Logout
curl -s -X POST "${BASE_URL}/api/v1/auth/logout" \
  -H "Authorization: Bearer ${USER_TOKEN}"
```

## Error Handling

Always handle errors appropriately:

```python
try:
    response = requests.post(
        f"{base_url}/api/v1/auth/login",
        json={"username": username, "password": password, "project_secret": project_secret}
    )
    response.raise_for_status()
    data = response.json()
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 401:
        print("Invalid credentials")
    elif e.response.status_code == 404:
        print("User or project not found")
    else:
        print(f"Error: {e}")
except requests.exceptions.RequestException as e:
    print(f"Request failed: {e}")
```

## Next Steps

- See [Advanced Scenarios](advanced-scenarios.md) for more complex examples
- Review the [API Reference](../api-reference.md) for complete endpoint documentation
- Check out the [Python SDK](../python/README.md) for a more convenient integration

