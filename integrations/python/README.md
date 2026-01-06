# AuthentityCore Client - Python SDK

Python SDK for integrating with AuthentityCore (universal authorization and permission management system).

## Installation

```bash
pip install authentitycore-client
```

Or from source:

```bash
pip install -e .
```

## Quick Start

### Basic Usage

```python
from authentitycore_client import AuthentityCoreClient
from uuid import UUID

# Initialize client with project key
client = AuthentityCoreClient(
    base_url="https://your-authentitycore-server.com",
    project_key="your-project-key"
)

# Authenticate user
user_client = client.login(
    username="user@example.com",
    password="password123",
    project_secret=UUID("your-project-secret")
)

# Get current user info
user = user_client.auth.get_current_user()
print(f"User: {user.name}")

# Check permission
has_write = user_client.permissions.check(
    entity_id=UUID("550e8400-e29b-41d4-a716-446655440000"),
    item_id="document-123",
    required_permission="write"
)
print(f"Has write permission: {has_write}")
```

### Project-Level Operations

```python
from authentitycore_client import AuthentityCoreClient
from uuid import UUID

# Initialize with project key
client = AuthentityCoreClient(
    base_url="https://your-authentitycore-server.com",
    project_key="your-project-key"
)

project_id = UUID("660e8400-e29b-41d4-a716-446655440000")

# Create user
user = client.users.create(
    project_id=project_id,
    name="newuser@example.com",
    password="password123",
    active=True
)

# Create group
group = client.groups.create(
    project_id=project_id,
    name="Editors",
    active=True
)

# Add user to group
client.groups.add_user(project_id, group.ID, user.ID)

# Create external object
obj = client.external_objects.create(
    project_id=project_id,
    title="Document Collection",
    data={"type": "collection"}
)

# Assign permission
permission = client.permissions.create(
    project_id=project_id,
    entity_id=obj.ID,
    permissions="write",
    group_id=group.ID
)
```

## API Reference

### AuthentityCoreClient

Main client class that provides access to all modules.

#### Initialization

```python
AuthentityCoreClient(
    base_url: str,
    project_key: Optional[str] = None,
    user_token: Optional[str] = None
)
```

#### Methods

- `login(username, password, project_secret) -> AuthentityCoreClient`: Login and return new client with user token

#### Properties

- `auth`: Authentication client (requires user token)
- `users`: Users client (requires project key)
- `groups`: Groups client (requires project key)
- `permissions`: Permissions client (requires project key or user token)
- `external_objects`: External objects client (requires project key)

### AuthClient

Authentication operations.

- `login(username, password, project_secret) -> TokenResponse`
- `logout() -> bool`
- `get_current_user() -> UserResponse`
- `get_user_projects() -> List[ProjectResponse]`

### UsersClient

User management operations.

- `create(project_id, name, password, active, data) -> UserResponse`
- `list(project_id, skip, limit, search, sort_by, order) -> List[UserResponse]`
- `get_user(project_id, user_id) -> UserResponse`
- `update(project_id, user_id, name, password, active, data) -> UserResponse`
- `delete(project_id, user_id) -> bool`

### GroupsClient

Group management operations.

- `create(project_id, name, active) -> GroupResponse`
- `list(project_id, skip, limit, search, active, sort_by, order) -> List[GroupResponse]`
- `get_group(project_id, group_id) -> GroupResponse`
- `update(project_id, group_id, name, active) -> GroupResponse`
- `delete(project_id, group_id) -> bool`
- `add_user(project_id, group_id, user_id) -> bool`
- `remove_user(project_id, group_id, user_id) -> bool`
- `list_users(project_id, group_id, skip, limit, search, sort_by, order) -> List[Dict]`
- `list_permissions(project_id, group_id, skip, limit, entity_id, permissions, sort_by, order) -> Dict`

### PermissionsClient

Permission operations.

- `check(entity_id, item_id, required_permission) -> bool`
- `get_user_permissions(entity_id) -> Dict`
- `create(project_id, entity_id, permissions, user_id, group_id, item_id) -> PermissionDetailResponse`
- `list(project_id, skip, limit, user_id, group_id, entity_id, permissions, permission_type, sort_by, order) -> List[PermissionDetailResponse]`
- `get_permission(project_id, permission_id) -> PermissionDetailResponse`
- `update(project_id, permission_id, entity_id, permissions, item_id) -> PermissionDetailResponse` (edit permission)
- `delete(project_id, permission_id) -> bool`

### ExternalObjectsClient

External object management operations.

- `create(project_id, title, data) -> ExternalObjectResponse`
- `list(project_id, skip, limit, search, sort_by, order) -> List[ExternalObjectResponse]`
- `get_object(project_id, object_id) -> ExternalObjectResponse`
- `update(project_id, object_id, title, data) -> ExternalObjectResponse`
- `delete(project_id, object_id) -> bool`

## Error Handling

The SDK raises specific exceptions for different error types:

```python
from authentitycore_client import (
    AuthentityCoreException,
    AuthenticationError,
    NotFoundError,
    PermissionDenied,
    ValidationError,
    APIError
)

try:
    user = client.users.get(project_id, user_id)
except AuthentityCoreException:
    print("User not found")
except AuthenticationError:
    print("Invalid credentials")
except PermissionDenied:
    print("Permission denied")
except ValidationError as e:
    print(f"Validation error: {e}")
except APIError as e:
    print(f"API error: {e.status_code} - {e}")
```

## Examples

See the [examples directory](examples/) for more detailed examples.

## License

MIT License

