# AuthentityCore Integration Guide

This guide provides comprehensive documentation for integrating third-party services with AuthentityCore (universal authorization and permission management system).

## Table of Contents

1. [Overview](#overview)
2. [Quick Start](#quick-start)
3. [Authentication](#authentication)
4. [API Reference](#api-reference)
5. [Python SDK](#python-sdk)
6. [Examples](#examples)

## Overview

AuthentityCore provides a centralized authentication and permission management service for multiple projects. It supports:

- **User Authentication**: Login/logout with user tokens
- **Permission Management**: Fine-grained permissions for users and groups
- **Project Management**: Multi-tenant architecture with project isolation
- **External Objects**: Manage entities that require permission checks

### Key Concepts

- **Project Key**: Long-lived key for project-level operations (user/group/permission management)
- **User Key**: Short-lived token obtained via login for user-specific operations
- **External Objects**: Entities (e.g., documents, resources) that require permission checks
- **Permissions**: Access control levels (read, write, delete) for external objects

## Quick Start

### 1. Get Your Project Key

Contact your system administrator to obtain your project key. This key is used for all project-level operations.

### 2. Authenticate a User

```bash
curl -X POST "https://your-authentitycore-server.com/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "user@example.com",
    "password": "password123",
    "project_secret": "your-project-secret-key"
  }'
```

Response:
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_at": "2025-01-05T12:00:00Z"
}
```

### 3. Check Permissions

```bash
curl -X POST "https://your-authentitycore-server.com/api/v1/permissions/check" \
  -H "Authorization: Bearer <user-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "entity_id": "550e8400-e29b-41d4-a716-446655440000",
    "item_id": "item-123",
    "required_permission": "write"
  }'
```

## Authentication

See [authentication.md](authentication.md) for detailed authentication documentation.

### Key Types

1. **Project Key** (Project Secret)
   - Used for: User/group/permission management
   - Format: UUID string
   - Lifetime: No expiration
   - Header: `Authorization: Bearer <project-key>`

2. **User Key** (User Token)
   - Used for: Permission checks, user info
   - Format: JWT token
   - Lifetime: Configurable (default: 24 hours)
   - Header: `Authorization: Bearer <user-token>`
   - Obtained via: `/api/v1/auth/login`

## API Reference

See [api-reference.md](api-reference.md) for complete API documentation.

### Base URL

All API endpoints are prefixed with:
```
https://your-authentitycore-server.com/api/v1
```

### Common Endpoints

- **Authentication**: `/api/v1/auth/*`
- **Users**: `/api/v1/projects/{project_id}/users/*`
- **Groups**: `/api/v1/projects/{project_id}/groups/*`
- **Permissions**: `/api/v1/permissions/*` and `/api/v1/projects/{project_id}/permissions/*`
  - Check permissions (user token)
  - Get user permissions (user token)
  - Create, list, get, update, delete permissions (project key)
- **External Objects**: `/api/v1/projects/{project_id}/external-objects/*`

## Python SDK

The Python SDK provides a convenient interface for integrating with AuthentityCore.

### Installation

```bash
pip install authentitycore-client
```

### Basic Usage

```python
from authentitycore_client import AuthentityCoreClient

# Initialize client with project key
client = AuthentityCoreClient(
    base_url="https://your-authentitycore-server.com",
    project_key="your-project-key"
)

# Authenticate user
token_response = client.auth.login(
    username="user@example.com",
    password="password123",
    project_secret="your-project-secret"
)

# Use user token for subsequent requests
user_client = AuthentityCoreClient(
    base_url="https://your-authentitycore-server.com",
    user_token=token_response.token
)

# Check permission
has_permission = user_client.permissions.check(
    entity_id="550e8400-e29b-41d4-a716-446655440000",
    item_id="item-123",
    required_permission="write"
)
```

See the [Python SDK README](python/README.md) for detailed documentation.

## Examples

- [Basic Integration](examples/basic-integration.md) - Simple login and permission checks
- [Advanced Scenarios](examples/advanced-scenarios.md) - User/group management, complex permission scenarios

## Error Handling

All API endpoints return standard HTTP status codes:

- `200 OK`: Success
- `400 Bad Request`: Invalid request parameters
- `401 Unauthorized`: Invalid or missing authentication
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

Error responses include a `detail` field with a description:

```json
{
  "detail": "User not found in project"
}
```

## Rate Limiting

API requests are subject to rate limiting. When rate limited, you'll receive a `429 Too Many Requests` response with a `Retry-After` header indicating when to retry.

## Support

For issues, questions, or feature requests, please contact your system administrator or refer to the project documentation.

