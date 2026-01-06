# Tests

This directory contains all tests for AuthentityCore.

## Structure

```
tests/
├── conftest.py           # Pytest configuration and fixtures
├── unit/                 # Unit tests
│   ├── test_password_service.py
│   └── test_token_service.py
├── integration/          # Integration tests
│   └── test_auth_api.py
└── fixtures/             # Test fixtures and helpers
```

## Running Tests

### All Tests
```bash
pytest
```

### With Coverage
```bash
pytest --cov=. --cov-report=html
```

### Specific Test File
```bash
pytest tests/unit/test_password_service.py
```

### Specific Test
```bash
pytest tests/unit/test_password_service.py::TestPasswordService::test_hash_password
```

### By Marker
```bash
# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Run only auth-related tests
pytest -m auth
```

## Test Categories

- **Unit Tests** (`tests/unit/`): Test individual functions and classes in isolation
- **Integration Tests** (`tests/integration/`): Test API endpoints and database interactions

## Test Markers

- `@pytest.mark.unit` - Unit tests
- `@pytest.mark.integration` - Integration tests
- `@pytest.mark.slow` - Slow running tests
- `@pytest.mark.auth` - Authentication related tests
- `@pytest.mark.api` - API endpoint tests

## Fixtures

Common fixtures available in `conftest.py`:

- `db_session` - Async database session (fresh for each test)
- `client` - Async HTTP test client
- `master_key` - Test master key
- `project_key` - Test project key
- `test_user_data` - Sample user data
- `test_project_data` - Sample project data

## Writing Tests

### Unit Test Example

```python
import pytest
from auth.password_service import verify_password, get_password_hash

class TestPasswordService:
    def test_hash_password(self):
        password = "test123"
        hashed = get_password_hash(password)
        assert hashed != password
        assert verify_password(password, hashed) is True
```

### Integration Test Example

```python
import pytest
from uuid import uuid4

@pytest.mark.integration
@pytest.mark.asyncio
async def test_login_success(client, db_session):
    # Setup test data
    # ...
    
    # Make request
    response = await client.post("/api/v1/auth/login", json={...})
    
    # Assert
    assert response.status_code == 200
```

## Coverage

We aim for at least 70% code coverage. View coverage report:

```bash
pytest --cov=. --cov-report=html
open htmlcov/index.html
```

