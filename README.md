# AuthentityCore

Universal authorization and permission management system for other services.

## Description

AuthentityCore provides a centralized authorization and access control system for multiple services. The project uses token-based authorization and supports a flexible permission system based on groups and individual user permissions.

## Project Structure

```
authentitycore/
├── api/                    # API endpoints
│   ├── auth.py            # Authorization
│   ├── project.py         # Project management
│   └── permissions.py     # Permission checks
├── auth/                  # Authorization module
│   ├── token_service.py  # Token operations
│   ├── password_service.py # Password operations
│   └── auth_dependencies.py # FastAPI dependencies
├── database/              # Database operations
│   ├── models.py         # SQLAlchemy models
│   ├── session.py        # Database sessions
│   └── alembic/          # Alembic migrations
├── services/              # Business logic
│   └── permission_service.py # Permission checks
├── schemas/              # Pydantic schemas
│   ├── auth.py
│   ├── project.py
│   └── permissions.py
├── repositories/          # Repository layer
│   ├── base.py           # Base repository
│   ├── user_repository.py
│   ├── project_repository.py
│   └── ...
├── dashboard/             # Vue.js Admin Dashboard
│   ├── src/              # Vue application source
│   ├── public/           # Static assets
│   ├── Dockerfile        # Dashboard container config
│   └── nginx.conf        # Nginx config for dashboard
├── config.py             # Application settings
├── main.py               # FastAPI entry point
├── requirements.txt       # Python dependencies
├── docker-compose.yml    # Docker environment
└── nginx.conf            # Main nginx proxy config
```

## Installation and Setup

### 1. Activate Virtual Environment

Virtual environment is already created in `.venv`. To activate:

**Windows:**
```bash
.venv\Scripts\activate
```

**Linux/Mac:**
```bash
source .venv/bin/activate
```

### 2. Install Dependencies

Dependencies are already installed. To reinstall:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create `.env` file based on `.env.example`:

```bash
# Database
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=sso_db

# Redis (optional - can be disabled)
REDIS_ENABLED=true  # Set to false to disable Redis completely
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# JWT
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Token settings
TOKEN_EXPIRE_HOURS=24
USER_KEY_EXPIRE_HOURS=24

# Cache settings
CACHE_ENABLED=true
CACHE_TOKEN_TTL=3600
CACHE_PERMISSION_TTL=300

# Master key (required)
MASTER_KEY=master-key-for-development-only

# Auth providers
AUTH_DEFAULT_PROVIDER=password
AUTH_OAUTH_DEFAULT_PROVIDER=google

# External auth (optional)
EXTERNAL_AUTH_URL=
EXTERNAL_AUTH_CALLBACK_URL=
EXTERNAL_AUTH_ALLOWED_IPS=
AUTH_VERIFICATION_TTL=300

# 2FA (optional)
AUTH_2FA_URL=
AUTH_2FA_ENABLED=false
AUTH_2FA_CALLBACK_URL=

# Quotas
AUTH_QUOTA_PENDING_MAX=100
AUTH_QUOTA_TOKENS_PER_HOUR=3
AUTH_QUOTA_TOKEN_REQUEST_SECONDS=60
```

See `.env.example` for all available configuration options.

### 4. Start Docker Containers

```bash
docker-compose up -d
```

This will start:
- PostgreSQL on port 5432
- Redis on port 6379 (optional - can be disabled via REDIS_ENABLED=false)

### 5. Create Migrations (Optional)

**Important:** According to requirements, migrations should not be run. However, to create migrations (without applying) use:

```bash
cd database
alembic revision --autogenerate -m "Initial migration"
```

This will create a migration file but will not apply it to the database.

### 6. Run Application

```bash
uvicorn main:app --reload
```

Application will be available at: http://localhost:8000

API documentation (Swagger): http://localhost:8000/docs

## Admin Dashboard

The project includes a Vue.js admin dashboard for managing the SSO system.

### Dashboard Features

- **Project Management**: Create, view, and manage projects
- **User Management**: Manage users across all projects
- **Permission System**: Handle permissions and access control
- **Groups Management**: Organize users into groups
- **External Objects**: Manage external objects per project
- **Responsive Design**: Built with Tailwind CSS and Vue 3

### Running the Dashboard

#### Development Mode

1. Navigate to dashboard directory:
```bash
cd dashboard
```

2. Install dependencies:
```bash
npm install
```

3. Start development server:
```bash
npm run dev
```

Dashboard will be available at: http://localhost:5173

#### Production Mode (Docker)

The dashboard is included in the docker-compose setup:

```bash
docker-compose up --build
```

Dashboard will be available at: http://localhost (port 80)

### Dashboard Login

Use the following credentials for development:
- **Username**: Any existing user
- **Password**: User's password
- **Project Secret**: `master-key-for-development-only` (from docker-compose.yml)

## User Levels and API Structure

### User Levels

The system supports three levels of users with different capabilities:

#### 1. Zero Users (System Administrators)
- **Definition**: Users with `project_id = NULL` in the database
- **Creation**: Created via Internal API with **Master Key** authorization
- **Capabilities**:
  - Can be assigned to multiple projects
  - Can create new projects (when assigned)
  - System-level administrators
- **Authentication**: Use **Master Key** for internal API operations
- **Use Case**: System administrators who manage the entire SSO system

#### 2. Project Users
- **Definition**: Users with `project_id != NULL` - created within a specific project
- **Creation**: Created via Internal API with **Project Key** authorization
- **Capabilities**:
  - Automatically belong to the project where they were created
  - Can be assigned to groups within their project
  - Can receive permissions for external objects in their project
- **Authentication**: 
  - Use **Project Key** for project management operations (Internal API)
  - Use **User Key** (token) for accessing their own data (External API)
- **Use Case**: Regular users working within a specific project

#### 3. Regular Users (Authenticated Users)
- **Definition**: Any user (zero user or project user) who has logged in and received a token
- **Authentication**: Use **User Key** (token) obtained via `/api/v1/auth/login`
- **Capabilities**:
  - View their own information
  - Check their permissions
  - Access project information they belong to
- **Use Case**: End-users of services that integrate with SSO

### Authentication Keys

The system uses three types of authentication keys:

#### Master Key
- **Type**: Environment variable (`MASTER_KEY`)
- **Usage**: Internal API operations
- **Access Level**: Full system access
- **Required For**:
  - Creating/listing/deleting projects
  - Creating/listing/updating/deleting zero users
  - All user management operations

#### Project Key (Project Secret)
- **Type**: UUID stored in `projects.secret`
- **Usage**: Internal API and External API operations
- **Access Level**: Project-specific access
- **Required For**:
  - Creating/managing project users
  - Managing groups within a project
  - Managing permissions within a project
  - Managing external objects within a project
  - User login (as `project_secret` parameter)

#### User Key (Token)
- **Type**: JWT token obtained via `/api/v1/auth/login`
- **Usage**: External API operations
- **Access Level**: User-specific access
- **Required For**:
  - Viewing own user information
  - Checking own permissions
  - Accessing own project list

### API Structure

The system provides two API layers:

#### Internal API (`/api/internal/*`)
- **Purpose**: Administrative operations for system and project management
- **Authentication**: Master Key or Project Key
- **Access Control**: IP whitelist (middleware)
- **Documentation**: Not publicly exposed to end users
- **Available To**:
  - **Master Key**: All internal endpoints (project management, user management)
  - **Project Key**: Project-specific endpoints (users, groups, permissions, external objects)

#### External API (`/api/v1/*`)
- **Purpose**: User-facing operations for authentication and permission checking
- **Authentication**: User Key (token) or Project Key
- **Access Control**: Public (no IP restrictions)
- **Documentation**: Publicly available (Swagger UI)
- **Available To**:
  - **User Key**: User-specific endpoints (auth info, permission checks)
  - **Project Key**: Project information endpoints

### API Access Matrix

| Endpoint Category | Master Key | Project Key | User Key |
|------------------|------------|-------------|----------|
| **Internal API** |
| Projects (CRUD) | ✅ All | ❌ None | ❌ None |
| Zero Users (CRUD) | ✅ All | ❌ None | ❌ None |
| Project Users | ✅ All | ✅ Own Project | ❌ None |
| Groups | ❌ None | ✅ Own Project | ❌ None |
| Permissions | ❌ None | ✅ Own Project | ❌ None |
| External Objects | ❌ None | ✅ Own Project | ❌ None |
| **External API** |
| User Login | ❌ None | ✅ (as param) | ❌ None |
| User Info (`/me`) | ❌ None | ❌ None | ✅ Own |
| User Projects | ❌ None | ❌ None | ✅ Own |
| Check Permissions | ❌ None | ❌ None | ✅ Own |
| Get User Permissions | ❌ None | ✅ (by user_id) | ✅ Own |
| Project Info | ❌ None | ✅ Own | ❌ None |

## API Endpoints

### External API (`/api/v1/*`)

#### Authentication
- `POST /api/v1/auth/login` - Universal authentication endpoint (supports password, OAuth, external providers)
- `POST /api/v1/auth/login/password` - Legacy password login (backward compatibility)
- `GET /api/v1/auth/status/{verification_id}` - Check authentication status
- `POST /api/v1/auth/external/initiate` - Initiate external authentication
- `POST /api/v1/auth/callback/external` - Callback endpoint for external auth service
- `POST /api/v1/auth/callback/2fa` - Callback endpoint for 2FA service
- `GET /api/v1/auth/oauth/{provider}/redirect` - Get OAuth redirect URL
- `POST /api/v1/auth/logout` - Logout (revoke token) (requires user key)
- `GET /api/v1/auth/me` - Get current user information (requires user key)
- `GET /api/v1/auth/me/projects` - Get list of user's projects (requires user key)

#### Information
- `GET /api/v1/projects/{project_id}` - Get project information (requires project key)
- `GET /api/v1/projects/{project_id}/groups` - Get list of project groups (requires project key)

#### Permissions
- `POST /api/v1/permissions/check` - Check user permission (requires user key)
- `GET /api/v1/permissions/me` - Get all user permissions (requires user key)
- `GET /api/v1/permissions/me?entity_id={id}` - Get user permissions for entity (requires user key)
- `GET /api/v1/permissions/users/{user_id}/permissions` - Get user permissions (requires project key)
- `GET /api/v1/permissions/projects/{project_id}/groups/{group_id}/permissions` - Get group permissions (requires project key)

### Internal API (`/api/internal/*`)

**Note**: Internal API requires IP whitelist access. All endpoints require Master Key or Project Key authorization.

#### Projects (Master Key)
- `POST /api/internal/projects` - Create project
- `GET /api/internal/projects` - List all projects
  - Query parameters:
    - `skip` (int, default: 0) - Number of records to skip
    - `limit` (int, default: 100, max: 1000) - Maximum number of records
    - `search` (string, optional) - Search by title (case-insensitive)
    - `sort_by` (string, optional) - Sort by field: `title`, `ID` (default: `ID`)
    - `order` (string, default: `asc`) - Sort order: `asc`, `desc`
- `GET /api/internal/projects/{project_id}` - Get project information
- `PUT /api/internal/projects/{project_id}` - Update project
- `DELETE /api/internal/projects/{project_id}` - Delete project
- `POST /api/internal/projects/{project_id}/rotate` - Rotate project secret

#### Users (Master Key)
- `POST /api/internal/users` - Create zero user
- `GET /api/internal/users` - List all users
  - Query parameters:
    - `skip` (int, default: 0) - Number of records to skip
    - `limit` (int, default: 100, max: 1000) - Maximum number of records
    - `search` (string, optional) - Search by name (case-insensitive)
    - `project_id` (UUID, optional) - Filter by project_id (None = zero users, UUID = project users)
    - `sort_by` (string, optional) - Sort by field: `name`, `ID` (default: `ID`)
    - `order` (string, default: `asc`) - Sort order: `asc`, `desc`
- `GET /api/internal/users/{user_id}` - Get user information
- `PUT /api/internal/users/{user_id}` - Update user
- `DELETE /api/internal/users/{user_id}` - Delete user

#### Project Users (Project Key)
- `POST /api/internal/users/projects/{project_id}/users` - Create project user
- `GET /api/internal/users/projects/{project_id}/users` - List project users
  - Query parameters:
    - `skip` (int, default: 0) - Number of records to skip
    - `limit` (int, default: 100, max: 1000) - Maximum number of records
    - `search` (string, optional) - Search by name (case-insensitive)
    - `sort_by` (string, optional) - Sort by field: `name`, `ID` (default: `ID`)
    - `order` (string, default: `asc`) - Sort order: `asc`, `desc`
- `PUT /api/internal/users/projects/{project_id}/users/{user_id}` - Update project user
- `DELETE /api/internal/users/projects/{project_id}/users/{user_id}` - Remove user from project
- `POST /api/internal/users/projects/{project_id}/users/{user_id}` - Assign user to project
- `DELETE /api/internal/users/projects/{project_id}/users/{user_id}` - Unassign user from project

#### Groups (Project Key)
- `POST /api/internal/projects/{project_id}/groups` - Create group
- `GET /api/internal/projects/{project_id}/groups` - List groups
  - Query parameters:
    - `skip` (int, default: 0) - Number of records to skip
    - `limit` (int, default: 100, max: 1000) - Maximum number of records
    - `search` (string, optional) - Search by name (case-insensitive)
    - `sort_by` (string, optional) - Sort by field: `name`, `ID` (default: `ID`)
    - `order` (string, default: `asc`) - Sort order: `asc`, `desc`
- `GET /api/internal/projects/{project_id}/groups/{group_id}` - Get group information
- `PUT /api/internal/projects/{project_id}/groups/{group_id}` - Update group
- `DELETE /api/internal/projects/{project_id}/groups/{group_id}` - Delete group
- `POST /api/internal/projects/{project_id}/groups/{group_id}/users/{user_id}` - Add user to group
- `DELETE /api/internal/projects/{project_id}/groups/{group_id}/users/{user_id}` - Remove user from group
- `GET /api/internal/projects/{project_id}/groups/{group_id}/users` - List group users
  - Query parameters:
    - `skip` (int, default: 0) - Number of records to skip
    - `limit` (int, default: 100, max: 1000) - Maximum number of records
    - `search` (string, optional) - Search by user name (case-insensitive)
    - `sort_by` (string, optional) - Sort by field: `name`, `ID` (default: `ID`)
    - `order` (string, default: `asc`) - Sort order: `asc`, `desc`

#### Permissions (Project Key)
- `POST /api/internal/projects/{project_id}/permissions` - Create permission (user or group)
- `GET /api/internal/projects/{project_id}/permissions` - List permissions
  - Query parameters:
    - `skip` (int, default: 0) - Number of records to skip
    - `limit` (int, default: 100, max: 1000) - Maximum number of records
    - `user_id` (UUID, optional) - Filter by user_id
    - `group_id` (UUID, optional) - Filter by group_id
    - `entity_id` (UUID, optional) - Filter by entity_id
    - `permissions` (string, optional) - Filter by permissions type: `read`, `write`, `delete`, `admin`
    - `sort_by` (string, optional) - Sort by field: `entity_id`, `permissions`, `ID` (default: `ID`)
    - `order` (string, default: `asc`) - Sort order: `asc`, `desc`
- `GET /api/internal/projects/{project_id}/permissions/{permission_id}` - Get permission information
- `PUT /api/internal/projects/{project_id}/permissions/{permission_id}` - Update permission
- `DELETE /api/internal/projects/{project_id}/permissions/{permission_id}` - Delete permission

#### External Objects (Project Key)
- `POST /api/internal/projects/{project_id}/external-objects` - Create external object
- `GET /api/internal/projects/{project_id}/external-objects` - List external objects
  - Query parameters:
    - `skip` (int, default: 0) - Number of records to skip
    - `limit` (int, default: 100, max: 1000) - Maximum number of records
    - `search` (string, optional) - Search by title (case-insensitive)
    - `sort_by` (string, optional) - Sort by field: `title`, `ID` (default: `ID`)
    - `order` (string, default: `asc`) - Sort order: `asc`, `desc`
- `GET /api/internal/projects/{project_id}/external-objects/{object_id}` - Get external object information
- `PUT /api/internal/projects/{project_id}/external-objects/{object_id}` - Update external object
- `DELETE /api/internal/projects/{project_id}/external-objects/{object_id}` - Delete external object

## Multiple Authentication Providers

AuthentityCore supports multiple authentication providers:

### 1. Password Provider (Default)
- Traditional username/password authentication
- Uses bcrypt for password hashing
- Default provider if not specified

### 2. OAuth Provider
- Supports OAuth 2.0 Authorization Code flow
- Multiple OAuth providers per project (Google, GitHub, etc.)
- OAuth credentials stored in `Project.data["oauth"]`
- Default OAuth provider: Google

### 3. External Provider
- Delegates authentication to external service
- Asynchronous authentication flow
- Supports custom metadata in requests
- Requires `EXTERNAL_AUTH_URL` and `EXTERNAL_AUTH_CALLBACK_URL`

### Authentication Flow

#### Password Flow
1. Client sends username, password, project_secret
2. Server validates credentials
3. Server returns token immediately (or pending if 2FA enabled)

#### OAuth Flow
1. Client requests OAuth redirect URL
2. User authorizes with OAuth provider
3. Client receives authorization code
4. Client sends code to login endpoint
5. Server exchanges code for token
6. Server returns token (or pending if 2FA enabled)

#### External Flow
1. Client sends username, project_secret, optional data
2. Server creates verification request
3. Server sends request to external service
4. Server returns `pending` status with verification_id
5. External service processes and calls callback
6. Client polls status endpoint or receives callback
7. Server returns token when ready (or pending if 2FA enabled)

### Two-Factor Authentication (2FA)

2FA can be enabled via `AUTH_2FA_ENABLED=true` and `AUTH_2FA_URL`.

When 2FA is enabled:
- After primary authentication, status remains `pending`
- 2FA service is called with verification_id
- Status changes to `success` only after 2FA passes
- 2FA status: `disabled`, `processing`, `passed`, `failed`

### Quotas

System enforces quotas to prevent abuse:
- **Global pending requests**: Maximum pending auth requests system-wide
- **Token request rate**: Minimum seconds between token requests per user
- **Tokens per hour**: Maximum tokens issued per user per hour

### Configuration

OAuth credentials are stored in project's `data` field:

```json
{
  "oauth": {
    "google": {
      "client_id": "...",
      "client_secret": "...",
      "auth_url": "https://accounts.google.com/o/oauth2/v2/auth",
      "token_url": "https://oauth2.googleapis.com/token",
      "userinfo_url": "https://www.googleapis.com/oauth2/v2/userinfo",
      "redirect_uri": "...",
      "scope": "openid email profile"
    }
  }
}
```

## Database Schema

Project uses the following database schema:

- **user** - System users
- **projects** - Projects with unique secret keys (includes `data` field for OAuth config)
- **user_to_project** - User-project relationship (many-to-many)
- **tokens** - Authorization tokens
- **authorization_requests** - Multi-provider authentication requests
- **user_group** - User groups in projects
- **user_to_user_group** - User-group relationship
- **external_objects** - External objects for permission management
- **group_permissions** - Group access permissions
- **user_permissions** - Individual user access permissions

## Usage Examples

### 1. Create Project (Internal API - Master Key)

```bash
curl -X POST "http://localhost:8000/api/internal/projects" \
  -H "Authorization: Bearer <master-key>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My Project"
  }'
```

Response contains project ID and secret key (project key).

### 2. Create Zero User (Internal API - Master Key)

```bash
curl -X POST "http://localhost:8000/api/internal/users" \
  -H "Authorization: Bearer <master-key>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "admin",
    "password": "securepassword123"
  }'
```

### 3. Create Project User (Internal API - Project Key)

```bash
curl -X POST "http://localhost:8000/api/internal/users/projects/{project_id}/users" \
  -H "Authorization: Bearer <project-secret>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "projectuser",
    "password": "securepassword123"
  }'
```

### 4. User Login (External API - Public)

#### Password Authentication (Default)

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "projectuser",
    "password": "securepassword123",
    "project_secret": "project-secret-uuid-here",
    "provider": "password"
  }'
```

#### OAuth Authentication

```bash
# First, get OAuth redirect URL
curl -X GET "http://localhost:8000/api/v1/auth/oauth/google/redirect?project_secret=project-secret-uuid-here"

# After user authorizes, use the auth code
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "projectuser",
    "project_secret": "project-secret-uuid-here",
    "provider": "oauth",
    "provider_name": "google",
    "auth_code": "oauth-authorization-code"
  }'
```

#### External Authentication

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "projectuser",
    "project_secret": "project-secret-uuid-here",
    "provider": "external",
    "data": "optional-metadata"
  }'
```

Response format:
- **Success**: `{"status": "success", "token": "..."}`
- **Pending**: `{"status": "pending", "verification_id": "..."}` (check status later)
- **Failed**: `{"status": "failed", "message": "..."}`

For pending requests, check status:
```bash
curl -X GET "http://localhost:8000/api/v1/auth/status/{verification_id}"
```

Response contains a token (user key) that should be used in the `Authorization: Bearer <token>` header.

### 5. Get Current User Information (External API - User Key)

```bash
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer <user-token>"
```

### 6. Check Permissions (External API - User Key)

```bash
curl -X POST "http://localhost:8000/api/v1/permissions/check" \
  -H "Authorization: Bearer <user-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "entity_id": "entity-uuid",
    "item_id": "optional-item-id",
    "required_permission": "read"
  }'
```

### 7. Create Group (Internal API - Project Key)

```bash
curl -X POST "http://localhost:8000/api/internal/projects/{project_id}/groups" \
  -H "Authorization: Bearer <project-secret>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Developers"
  }'
```

## Permissions

System supports the following permission types:

- `read` - Read
- `write` - Write (includes read)
- `delete` - Delete (includes read and write)
- `admin` - Administrator (includes all permissions)

## Technologies

- **FastAPI** - Web framework
- **SQLAlchemy** - ORM
- **Alembic** - Database migrations
- **PostgreSQL** - Database
- **Redis** - Cache and sessions (optional - can be disabled)
- **Pydantic** - Data validation
- **Passlib** - Password hashing

## Testing

### Running Tests

```bash
# Install test dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_auth.py

# Run specific test
pytest tests/test_auth.py::test_login_success
```

### Test Structure

- `tests/unit/` - Unit tests for services and utilities
- `tests/integration/` - Integration tests for API endpoints
- `tests/fixtures/` - Test fixtures and helpers

### Coverage

We aim for at least 70% code coverage. View coverage report:

```bash
pytest --cov=. --cov-report=html
open htmlcov/index.html
```

## Redis (Optional)

Redis is used for caching tokens and permissions to improve performance. However, **Redis is optional** - the application can work without it.

### To disable Redis:

Set in your environment:
```bash
REDIS_ENABLED=false
```

Or disable caching only:
```bash
CACHE_ENABLED=false
```

If Redis is enabled but unavailable, the application will automatically disable caching and continue working normally.

See [REDIS_OPTIONAL.md](./REDIS_OPTIONAL.md) for detailed information.

## Notes

- Tokens have expiration time (24 hours by default)
- Passwords are stored in hashed form (bcrypt)
- Project secret keys are generated automatically on creation
- Alembic migrations are configured but not applied (according to requirements)
- Redis is optional - application works without it (caching disabled)