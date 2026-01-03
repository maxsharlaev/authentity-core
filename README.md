# SSO Project

Universal authorization and permission management system for other services.

## Description

SSO project provides a centralized authorization and access control system for multiple services. The project uses token-based authorization and supports a flexible permission system based on groups and individual user permissions.

## Project Structure

```
sso-project/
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
├── config.py             # Application settings
├── main.py               # FastAPI entry point
├── requirements.txt       # Python dependencies
└── docker-compose.yml    # Docker environment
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

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# JWT
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Token settings
TOKEN_EXPIRE_HOURS=24
```

### 4. Start Docker Containers

```bash
docker-compose up -d
```

This will start:
- PostgreSQL on port 5432
- Redis on port 6379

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

## API Endpoints

### Authorization

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get token
- `POST /api/auth/logout` - Logout (revoke token)
- `GET /api/auth/me` - Get current user information

### Projects

- `POST /api/projects` - Create project
- `GET /api/projects/{project_id}` - Get project information

### Permissions

- `POST /api/permissions/check` - Check permissions (requires authorization)

## Database Schema

Project uses the following database schema:

- **user** - System users
- **projects** - Projects with unique secret keys
- **user_to_project** - User-project relationship (many-to-many)
- **tokens** - Authorization tokens
- **user_group** - User groups in projects
- **user_to_user_group** - User-group relationship
- **external_objects** - External objects for permission management
- **group_permissions** - Group access permissions
- **user_permissions** - Individual user access permissions

## Usage Examples

### 1. Register User

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "testuser",
    "password": "testpassword123"
  }'
```

### 2. Create Project

```bash
curl -X POST "http://localhost:8000/api/projects" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My Project"
  }'
```

### 3. Login

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "testpassword123",
    "project_secret": "project-secret-uuid-here"
  }'
```

Response contains a token that should be used in the `Authorization: Bearer <token>` header

### 4. Check Permissions

```bash
curl -X POST "http://localhost:8000/api/permissions/check" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "entity_id": "entity-uuid",
    "item_id": "optional-item-id",
    "required_permission": "read"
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
- **Redis** - Cache and sessions
- **Pydantic** - Data validation
- **Passlib** - Password hashing

## Notes

- Tokens have expiration time (24 hours by default)
- Passwords are stored in hashed form (bcrypt)
- Project secret keys are generated automatically on creation
- Alembic migrations are configured but not applied (according to requirements)
