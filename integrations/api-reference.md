# API Reference

Complete reference for all external API v1 endpoints.

## Base URL

```
https://your-authentitycore-server.com/api/v1
```

## Authentication

All endpoints require authentication via either:
- **Project Key**: `Authorization: Bearer <project-key>` (for project-level operations)
- **User Token**: `Authorization: Bearer <user-token>` (for user-level operations)

See [authentication.md](authentication.md) for details.

## Common Query Parameters

Many list endpoints support pagination, search, filtering, and sorting:

- `skip` (int, default: 0): Number of records to skip
- `limit` (int, default: 100, max: 1000): Maximum number of records
- `search` (string, optional): Search string for text fields
- `sort_by` (string, optional): Field to sort by
- `order` (string, default: "asc"): Sort order - "asc" or "desc"

## Authentication Endpoints

### POST /api/v1/auth/login

Authenticate user and obtain user token.

**Authentication**: None (public endpoint)

**Request Body**:
```json
{
  "username": "user@example.com",
  "password": "password123",
  "project_secret": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response** (200 OK):
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_at": "2025-01-05T12:00:00Z"
}
```

**Errors**:
- `400 Bad Request`: Invalid credentials
- `404 Not Found`: User or project not found

---

### POST /api/v1/auth/logout

Revoke user token (logout).

**Authentication**: User Token

**Response** (200 OK):
```json
{
  "message": "Token revoked successfully"
}
```

---

### GET /api/v1/auth/me

Get current user information.

**Authentication**: User Token

**Response** (200 OK):
```json
{
  "ID": "550e8400-e29b-41d4-a716-446655440000",
  "name": "user@example.com",
  "project_id": "660e8400-e29b-41d4-a716-446655440000",
  "project_title": "My Project",
  "active": true,
  "data": {
    "status": "active",
    "tier": "premium"
  },
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-01-01T00:00:00Z"
}
```

---

### GET /api/v1/auth/me/projects

Get list of projects for current user.

**Authentication**: User Token

**Response** (200 OK):
```json
[
  {
    "ID": "660e8400-e29b-41d4-a716-446655440000",
    "title": "My Project",
    "secret": "770e8400-e29b-41d4-a716-446655440000",
    "active": true
  }
]
```

## User Management Endpoints (Project Key)

All user management endpoints require **Project Key** authentication.

### POST /api/v1/projects/{project_id}/users

Register new user in project.

**Authentication**: Project Key

**Request Body**:
```json
{
  "name": "newuser@example.com",
  "password": "password123",
  "active": true,
  "data": {
    "status": "active",
    "tier": "standard"
  }
}
```

**Response** (200 OK):
```json
{
  "ID": "550e8400-e29b-41d4-a716-446655440000",
  "name": "newuser@example.com",
  "project_id": "660e8400-e29b-41d4-a716-446655440000",
  "project_title": "My Project",
  "active": true,
  "data": {
    "status": "active",
    "tier": "standard"
  },
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-01-01T00:00:00Z"
}
```

---

### GET /api/v1/projects/{project_id}/users

Get list of project users.

**Authentication**: Project Key

**Query Parameters**:
- `skip` (int, default: 0)
- `limit` (int, default: 100, max: 1000)
- `search` (string, optional): Search by name
- `sort_by` (string, optional): "name" or "ID"
- `order` (string, default: "asc"): "asc" or "desc"

**Response** (200 OK):
```json
[
  {
    "ID": "550e8400-e29b-41d4-a716-446655440000",
    "name": "user@example.com",
    "project_id": "660e8400-e29b-41d4-a716-446655440000",
    "project_title": "My Project",
    "active": true,
    "data": null,
    "created_at": "2025-01-01T00:00:00Z",
    "updated_at": "2025-01-01T00:00:00Z"
  }
]
```

---

### GET /api/v1/projects/{project_id}/users/{user_id}

Get user details.

**Authentication**: Project Key

**Response** (200 OK):
```json
{
  "ID": "550e8400-e29b-41d4-a716-446655440000",
  "name": "user@example.com",
  "project_id": "660e8400-e29b-41d4-a716-446655440000",
  "project_title": "My Project",
  "active": true,
  "data": null,
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-01-01T00:00:00Z"
}
```

---

### PUT /api/v1/projects/{project_id}/users/{user_id}

Update user.

**Authentication**: Project Key

**Request Body**:
```json
{
  "name": "updated@example.com",
  "password": "newpassword123",
  "active": false,
  "data": {
    "status": "suspended"
  }
}
```

All fields are optional.

**Response** (200 OK): Same as GET user details

---

### DELETE /api/v1/projects/{project_id}/users/{user_id}

Delete user from project.

**Authentication**: Project Key

**Response** (200 OK):
```json
{
  "message": "User deleted successfully"
}
```

## Group Management Endpoints (Project Key)

All group management endpoints require **Project Key** authentication.

### POST /api/v1/projects/{project_id}/groups

Create group.

**Authentication**: Project Key

**Request Body**:
```json
{
  "name": "Administrators",
  "active": true
}
```

**Response** (200 OK):
```json
{
  "ID": "550e8400-e29b-41d4-a716-446655440000",
  "project_id": "660e8400-e29b-41d4-a716-446655440000",
  "project_title": "My Project",
  "name": "Administrators",
  "active": true,
  "users_count": 0,
  "permissions_count": 0,
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-01-01T00:00:00Z"
}
```

---

### GET /api/v1/projects/{project_id}/groups

Get list of project groups.

**Authentication**: Project Key

**Query Parameters**:
- `skip` (int, default: 0)
- `limit` (int, default: 100, max: 1000)
- `search` (string, optional): Search by name
- `active` (bool, optional): Filter by active status
- `sort_by` (string, optional): "name", "created_at", or "ID"
- `order` (string, default: "asc"): "asc" or "desc"

**Response** (200 OK):
```json
[
  {
    "ID": "550e8400-e29b-41d4-a716-446655440000",
    "project_id": "660e8400-e29b-41d4-a716-446655440000",
    "name": "Administrators",
    "active": true,
    "users_count": 5,
    "permissions_count": 10,
    "created_at": "2025-01-01T00:00:00Z",
    "updated_at": "2025-01-01T00:00:00Z"
  }
]
```

---

### GET /api/v1/projects/{project_id}/groups/{group_id}

Get group details.

**Authentication**: Project Key

**Response** (200 OK): Same as POST group response

---

### PUT /api/v1/projects/{project_id}/groups/{group_id}

Update group.

**Authentication**: Project Key

**Request Body**:
```json
{
  "name": "Updated Group Name",
  "active": false
}
```

All fields are optional.

**Response** (200 OK): Same as GET group details

---

### DELETE /api/v1/projects/{project_id}/groups/{group_id}

Delete group.

**Authentication**: Project Key

**Response** (200 OK):
```json
{
  "message": "Group deleted successfully"
}
```

---

### POST /api/v1/projects/{project_id}/groups/{group_id}/users/{user_id}

Add user to group.

**Authentication**: Project Key

**Response** (200 OK):
```json
{
  "message": "User added to group successfully",
  "user_to_group_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

---

### DELETE /api/v1/projects/{project_id}/groups/{group_id}/users/{user_id}

Remove user from group.

**Authentication**: Project Key

**Response** (200 OK):
```json
{
  "message": "User removed from group successfully"
}
```

---

### GET /api/v1/projects/{project_id}/groups/{group_id}/users

Get list of users in group.

**Authentication**: Project Key

**Query Parameters**:
- `skip` (int, default: 0)
- `limit` (int, default: 100, max: 1000)
- `search` (string, optional): Search by user name
- `sort_by` (string, optional): "name" or "ID"
- `order` (string, default: "asc"): "asc" or "desc"

**Response** (200 OK):
```json
[
  {
    "ID": "550e8400-e29b-41d4-a716-446655440000",
    "name": "user@example.com"
  }
]
```

## Permission Endpoints

### User-Level Permission Endpoints (User Token)

#### POST /api/v1/permissions/check

Check if user has required permission.

**Authentication**: User Token

**Request Body**:
```json
{
  "entity_id": "550e8400-e29b-41d4-a716-446655440000",
  "item_id": "item-123",
  "required_permission": "write"
}
```

**Response** (200 OK):
```json
{
  "has_permission": true,
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "project_id": "660e8400-e29b-41d4-a716-446655440000",
  "entity_id": "770e8400-e29b-41d4-a716-446655440000",
  "item_id": "item-123"
}
```

**Permission Types**: `read`, `write`, `delete`

---

#### GET /api/v1/permissions/me

Get all user permissions.

**Authentication**: User Token

**Query Parameters**:
- `entity_id` (UUID, optional): Filter by entity ID

**Response** (200 OK):
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "project_id": "660e8400-e29b-41d4-a716-446655440000",
  "permissions": [
    {
      "type": "user",
      "entity_id": "770e8400-e29b-41d4-a716-446655440000",
      "item_id": null,
      "permission": "write"
    },
    {
      "type": "group",
      "group_id": "880e8400-e29b-41d4-a716-446655440000",
      "group_name": "Administrators",
      "entity_id": "770e8400-e29b-41d4-a716-446655440000",
      "item_id": null,
      "permission": "read"
    }
  ]
}
```

---

#### GET /api/v1/permissions/users/{user_id}/permissions

Get user permissions (by project key).

**Authentication**: Project Key

**Query Parameters**:
- `entity_id` (UUID, optional): Filter by entity ID

**Response** (200 OK): Same as GET /api/v1/permissions/me

---

#### GET /api/v1/projects/{project_id}/groups/{group_id}/permissions

Get group permissions.

**Authentication**: Project Key

**Query Parameters**:
- `skip` (int, default: 0)
- `limit` (int, default: 100, max: 1000)
- `entity_id` (UUID, optional): Filter by entity ID
- `permissions` (string, optional): Filter by permission type ("read", "write", "delete")
- `sort_by` (string, optional): "entity_id", "permissions", or "ID"
- `order` (string, default: "asc"): "asc" or "desc"

**Response** (200 OK):
```json
{
  "group_id": "550e8400-e29b-41d4-a716-446655440000",
  "group_name": "Administrators",
  "project_id": "660e8400-e29b-41d4-a716-446655440000",
  "permissions": [
    {
      "ID": "990e8400-e29b-41d4-a716-446655440000",
      "entity_id": "770e8400-e29b-41d4-a716-446655440000",
      "item_id": null,
      "permission": "write",
      "created_at": "2025-01-01T00:00:00Z",
      "updated_at": "2025-01-01T00:00:00Z"
    }
  ]
}
```

### Project-Level Permission Management (Project Key)

Operations for managing permissions (both user and group permissions):
- **Create**: Add new permission
- **List**: Get list of permissions with filtering
- **Get**: Get permission details
- **Edit/Update**: Modify existing permission
- **Delete**: Remove permission

#### POST /api/v1/projects/{project_id}/permissions

Create permission (user or group).

**Authentication**: Project Key

**Request Body**:
```json
{
  "entity_id": "550e8400-e29b-41d4-a716-446655440000",
  "item_id": "item-123",
  "permissions": "write",
  "user_id": "660e8400-e29b-41d4-a716-446655440000"
}
```

OR

```json
{
  "entity_id": "550e8400-e29b-41d4-a716-446655440000",
  "item_id": "item-123",
  "permissions": "write",
  "group_id": "770e8400-e29b-41d4-a716-446655440000"
}
```

Either `user_id` or `group_id` must be provided, but not both.

**Response** (200 OK):
```json
{
  "ID": "880e8400-e29b-41d4-a716-446655440000",
  "entity_id": "550e8400-e29b-41d4-a716-446655440000",
  "entity_title": "Document",
  "item_id": "item-123",
  "permissions": "write",
  "user_id": "660e8400-e29b-41d4-a716-446655440000",
  "user_name": "user@example.com",
  "group_id": null,
  "group_name": null,
  "project_id": "990e8400-e29b-41d4-a716-446655440000",
  "project_title": "My Project",
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-01-01T00:00:00Z"
}
```

---

#### GET /api/v1/projects/{project_id}/permissions

Get list of permissions.

**Authentication**: Project Key

**Query Parameters**:
- `skip` (int, default: 0)
- `limit` (int, default: 100, max: 1000)
- `user_id` (UUID, optional): Filter by user ID
- `group_id` (UUID, optional): Filter by group ID
- `entity_id` (UUID, optional): Filter by entity ID
- `permissions` (string, optional): Filter by permission type
- `permission_type` (string, optional): "user", "group", or "all" (default: "all")
- `sort_by` (string, optional): "entity_id", "permissions", or "ID"
- `order` (string, default: "asc"): "asc" or "desc"

**Response** (200 OK):
```json
[
  {
    "ID": "880e8400-e29b-41d4-a716-446655440000",
    "entity_id": "550e8400-e29b-41d4-a716-446655440000",
    "entity_title": "Document",
    "item_id": "item-123",
    "permissions": "write",
    "user_id": "660e8400-e29b-41d4-a716-446655440000",
    "user_name": "user@example.com",
    "group_id": null,
    "group_name": null,
    "project_id": "990e8400-e29b-41d4-a716-446655440000",
    "project_title": "My Project",
    "created_at": "2025-01-01T00:00:00Z",
    "updated_at": "2025-01-01T00:00:00Z"
  }
]
```

---

#### GET /api/v1/projects/{project_id}/permissions/{permission_id}

Get permission details.

**Authentication**: Project Key

**Response** (200 OK): Same as POST permission response

---

#### PUT /api/v1/projects/{project_id}/permissions/{permission_id}

Edit/Update permission (works for both user and group permissions).

**Authentication**: Project Key

**Request Body**:
```json
{
  "entity_id": "550e8400-e29b-41d4-a716-446655440000",
  "item_id": "item-456",
  "permissions": "delete"
}
```

All fields are required. You can change:
- `entity_id`: Change the external object this permission applies to
- `item_id`: Change the specific item (or set to `null` for all items)
- `permissions`: Change the permission type (`read`, `write`, `delete`)

**Response** (200 OK):
```json
{
  "ID": "880e8400-e29b-41d4-a716-446655440000",
  "entity_id": "550e8400-e29b-41d4-a716-446655440000",
  "entity_title": "Document",
  "item_id": "item-456",
  "permissions": "delete",
  "user_id": "660e8400-e29b-41d4-a716-446655440000",
  "user_name": "user@example.com",
  "group_id": null,
  "group_name": null,
  "project_id": "990e8400-e29b-41d4-a716-446655440000",
  "project_title": "My Project",
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-01-01T12:00:00Z"
}
```

**Note**: This endpoint works for both user permissions and group permissions. The system automatically detects the permission type based on the permission_id.

---

#### DELETE /api/v1/projects/{project_id}/permissions/{permission_id}

Delete permission.

**Authentication**: Project Key

**Response** (200 OK):
```json
{
  "message": "Permission deleted successfully"
}
```

## External Object Endpoints (Project Key)

All external object endpoints require **Project Key** authentication.

### POST /api/v1/projects/{project_id}/external-objects

Create external object.

**Authentication**: Project Key

**Request Body**:
```json
{
  "title": "Document 123",
  "data": {
    "type": "document",
    "category": "legal"
  }
}
```

**Response** (200 OK):
```json
{
  "ID": "550e8400-e29b-41d4-a716-446655440000",
  "project_id": "660e8400-e29b-41d4-a716-446655440000",
  "project_title": "My Project",
  "title": "Document 123",
  "data": {
    "type": "document",
    "category": "legal"
  },
  "permissions_count": 0,
  "user_permissions_count": 0,
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-01-01T00:00:00Z"
}
```

---

### GET /api/v1/projects/{project_id}/external-objects

Get list of external objects.

**Authentication**: Project Key

**Query Parameters**:
- `skip` (int, default: 0)
- `limit` (int, default: 100, max: 1000)
- `search` (string, optional): Search by title
- `sort_by` (string, optional): "title", "created_at", or "ID"
- `order` (string, default: "asc"): "asc" or "desc"

**Response** (200 OK):
```json
[
  {
    "ID": "550e8400-e29b-41d4-a716-446655440000",
    "project_id": "660e8400-e29b-41d4-a716-446655440000",
    "project_title": "My Project",
    "title": "Document 123",
    "data": {
      "type": "document",
      "category": "legal"
    },
    "permissions_count": 5,
    "user_permissions_count": 2,
    "created_at": "2025-01-01T00:00:00Z",
    "updated_at": "2025-01-01T00:00:00Z"
  }
]
```

---

### GET /api/v1/projects/{project_id}/external-objects/{object_id}

Get external object details.

**Authentication**: Project Key

**Response** (200 OK): Same as POST external object response

---

### PUT /api/v1/projects/{project_id}/external-objects/{object_id}

Update external object.

**Authentication**: Project Key

**Request Body**:
```json
{
  "title": "Updated Document 123",
  "data": {
    "type": "document",
    "category": "legal",
    "status": "archived"
  }
}
```

**Response** (200 OK): Same as GET external object details

---

### DELETE /api/v1/projects/{project_id}/external-objects/{object_id}

Delete external object.

**Authentication**: Project Key

**Response** (200 OK):
```json
{
  "message": "External object deleted successfully"
}
```

## Project Information Endpoints

### GET /api/v1/projects/{project_id}

Get project information.

**Authentication**: Project Key

**Response** (200 OK):
```json
{
  "ID": "660e8400-e29b-41d4-a716-446655440000",
  "title": "My Project",
  "secret": "770e8400-e29b-41d4-a716-446655440000",
  "active": true
}
```

## Error Responses

All endpoints may return the following error responses:

### 400 Bad Request
```json
{
  "detail": "Invalid request parameters"
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid or expired token"
}
```

### 403 Forbidden
```json
{
  "detail": "Project ID mismatch"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

