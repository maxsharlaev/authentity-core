# Authentication Guide

This document describes authentication mechanisms in AuthentityCore.

## Overview

AuthentityCore supports multiple authentication providers and uses two types of authentication keys:

1. **Project Key** (Project Secret) - For project-level operations
2. **User Key** (User Token) - For user-level operations

## Authentication Providers

AuthentityCore supports three types of authentication providers:

### Password Provider (Default)
- Traditional username/password authentication
- Fast and synchronous
- No external dependencies

### OAuth Provider
- OAuth 2.0 Authorization Code flow
- Supports multiple providers (Google, GitHub, etc.)
- Requires OAuth credentials in project configuration

### External Provider
- Delegates authentication to external service
- Asynchronous flow with callback support
- Flexible for custom authentication requirements

## Project Key

### Description

The Project Key is a long-lived secret key associated with a project. It's used for all project-level management operations.

### Characteristics

- **Format**: UUID string
- **Lifetime**: No expiration (until manually rotated)
- **Storage**: Stored in `Project.secret` field in the database
- **Scope**: Project-level operations only
- **Security**: Should be kept secret and rotated periodically

### Obtaining a Project Key

Project keys are generated when a project is created. Contact your system administrator to obtain your project key.

### Usage

Include the project key in the `Authorization` header:

```bash
curl -X GET "https://your-authentitycore-server.com/api/v1/projects/{project_id}/users" \
  -H "Authorization: Bearer <project-key>"
```

### Operations Requiring Project Key

- User management (create, list, update, delete)
- Group management (create, list, update, delete)
- Permission management (create, list, update, delete)
- External object management (create, list, update, delete)
- Project information retrieval

### Key Rotation

Project keys can be rotated via the internal API. After rotation, update all integrations to use the new key.

## User Key (User Token)

### Description

The User Key is a short-lived JWT token obtained through user authentication. It's used for user-specific operations.

### Characteristics

- **Format**: JWT token string
- **Lifetime**: Configurable (default: 24 hours)
- **Storage**: Stored in `Token` table, cached in Redis
- **Scope**: User-specific operations only
- **Security**: Automatically expires, can be revoked

### Obtaining a User Key

#### Password Authentication

```bash
POST /api/v1/auth/login
Content-Type: application/json

{
  "username": "user@example.com",
  "password": "password123",
  "project_secret": "your-project-secret-key",
  "provider": "password"
}
```

Response (Success):
```json
{
  "status": "success",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

Response (Pending - for async auth or 2FA):
```json
{
  "status": "pending",
  "verification_id": "uuid-here"
}
```

Response (Failed):
```json
{
  "status": "failed",
  "message": "wrong credentials"
}
```

#### OAuth Authentication

Step 1: Get OAuth redirect URL
```bash
GET /api/v1/auth/oauth/{provider}/redirect?project_secret={project_secret}
```

Step 2: After user authorizes, use the code
```bash
POST /api/v1/auth/login
Content-Type: application/json

{
  "username": "user@example.com",
  "project_secret": "your-project-secret-key",
  "provider": "oauth",
  "provider_name": "google",
  "auth_code": "oauth-authorization-code"
}
```

#### External Authentication

```bash
POST /api/v1/auth/login
Content-Type: application/json

{
  "username": "user@example.com",
  "project_secret": "your-project-secret-key",
  "provider": "external",
  "data": "optional-metadata"
}
```

#### Checking Authentication Status

For pending requests, check status:
```bash
GET /api/v1/auth/status/{verification_id}
```

Response:
```json
{
  "status": "success|pending|failed|expired",
  "token": "..." // only if status is success
}
```

### Usage

Include the user token in the `Authorization` header:

```bash
curl -X GET "https://your-authentitycore-server.com/api/v1/auth/me" \
  -H "Authorization: Bearer <user-token>"
```

### Operations Requiring User Key

- Get current user information (`/api/v1/auth/me`)
- Get user projects (`/api/v1/auth/me/projects`)
- Check permissions (`/api/v1/permissions/check`)
- Get user permissions (`/api/v1/permissions/me`)

### Token Expiration

Tokens expire after a configured period (default: 24 hours). When a token expires:

1. The API returns `401 Unauthorized`
2. The client should re-authenticate via `/api/v1/auth/login`
3. The old token is automatically invalidated

### Token Revocation

Tokens can be revoked via logout:

```bash
POST /api/v1/auth/logout
Authorization: Bearer <user-token>
```

After logout, the token is immediately invalidated and cannot be used for subsequent requests.

## Authentication Flow

### Project-Level Operations

```
1. Client → API: Request with Project Key
2. API: Validate Project Key
3. API: Verify project_id matches key
4. API: Execute operation
5. API → Client: Response
```

### User-Level Operations

```
1. Client → API: POST /api/v1/auth/login (username, password, project_secret)
2. API: Validate credentials
3. API: Generate User Token
4. API → Client: Token + expiration
5. Client → API: Request with User Token
6. API: Validate User Token
7. API: Execute operation
8. API → Client: Response
```

## Security Best Practices

### Project Key

1. **Never commit keys to version control**
2. **Store keys securely** (environment variables, secret management systems)
3. **Rotate keys periodically** (recommended: every 90 days)
4. **Use HTTPS only** for all API requests
5. **Limit key access** to authorized personnel only

### User Token

1. **Store tokens securely** (secure storage, not in localStorage for web apps)
2. **Handle token expiration** gracefully (implement refresh logic)
3. **Revoke tokens on logout** (always call logout endpoint)
4. **Never expose tokens** in URLs or logs
5. **Use HTTPS only** for all API requests

## Error Responses

### Invalid Project Key

```json
{
  "detail": "Invalid project key"
}
```

Status: `401 Unauthorized`

### Invalid User Token

```json
{
  "detail": "Invalid or expired token"
}
```

Status: `401 Unauthorized`

### Project ID Mismatch

```json
{
  "detail": "Project ID mismatch"
}
```

Status: `403 Forbidden`

### Missing Authentication

```json
{
  "detail": "Not authenticated"
}
```

Status: `401 Unauthorized`

## Examples

### Python

```python
import requests

# Project key authentication
headers = {
    "Authorization": f"Bearer {project_key}",
    "Content-Type": "application/json"
}

response = requests.get(
    f"{base_url}/api/v1/projects/{project_id}/users",
    headers=headers
)

# User token authentication
login_response = requests.post(
    f"{base_url}/api/v1/auth/login",
    json={
        "username": "user@example.com",
        "password": "password123",
        "project_secret": project_secret
    }
)

user_token = login_response.json()["token"]

headers = {
    "Authorization": f"Bearer {user_token}",
    "Content-Type": "application/json"
}

response = requests.get(
    f"{base_url}/api/v1/auth/me",
    headers=headers
)
```

### JavaScript/TypeScript

```typescript
// Project key authentication
const headers = {
  'Authorization': `Bearer ${projectKey}`,
  'Content-Type': 'application/json'
};

const response = await fetch(
  `${baseUrl}/api/v1/projects/${projectId}/users`,
  { headers }
);

// User token authentication
const loginResponse = await fetch(`${baseUrl}/api/v1/auth/login`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    username: 'user@example.com',
    password: 'password123',
    project_secret: projectSecret
  })
});

const { token } = await loginResponse.json();

const userHeaders = {
  'Authorization': `Bearer ${token}`,
  'Content-Type': 'application/json'
};

const userResponse = await fetch(
  `${baseUrl}/api/v1/auth/me`,
  { headers: userHeaders }
);
```

## Next Steps

- Read the [API Reference](api-reference.md) for endpoint details
- Check out [Examples](examples/) for integration patterns
- Review the [Python SDK documentation](python/README.md) for SDK usage

