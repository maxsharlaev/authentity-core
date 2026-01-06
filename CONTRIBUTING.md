# Contributing to AuthentityCore

Thank you for your interest in contributing to AuthentityCore! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Respect different viewpoints and experiences

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in [Issues](https://github.com/your-org/authentitycore/issues)
2. If not, create a new issue with:
   - Clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (OS, Python version, etc.)
   - Error messages or logs

### Suggesting Features

1. Check existing issues and discussions
2. Create a new issue with:
   - Clear description of the feature
   - Use case and motivation
   - Proposed implementation (if you have ideas)

### Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass (`pytest`)
6. Update documentation if needed
7. Commit with clear messages (`git commit -m 'Add amazing feature'`)
8. Push to your branch (`git push origin feature/amazing-feature`)
9. Open a Pull Request

## Development Setup

### Prerequisites

- Python 3.8+
- PostgreSQL 15+
- Redis 7+
- Docker and Docker Compose (optional)

### Setup Steps

1. Clone the repository:
```bash
git clone https://github.com/your-org/authentitycore.git
cd authentitycore
```

2. Create virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Start services with Docker:
```bash
docker-compose up -d postgres redis
```

6. Run migrations:
```bash
cd database
alembic upgrade head
```

7. Run tests:
```bash
pytest
```

## Code Style

### Python

- Follow PEP 8 style guide
- Use type hints where possible
- Maximum line length: 100 characters
- Use `black` for formatting:
```bash
black .
```

- Use `mypy` for type checking:
```bash
mypy .
```

### Commit Messages

- Use present tense ("Add feature" not "Added feature")
- First line should be concise (50 chars or less)
- Add detailed description if needed
- Reference issues: "Fix #123"

Example:
```
Add user authentication endpoint

Implements POST /api/v1/auth/login endpoint with JWT token generation.
Includes validation and error handling.

Fixes #42
```

## Testing

- Write tests for all new features
- Aim for at least 70% code coverage
- Use descriptive test names
- Test both success and error cases

Run tests:
```bash
# All tests
pytest

# With coverage
pytest --cov=. --cov-report=html

# Specific test file
pytest tests/test_auth.py

# Specific test
pytest tests/test_auth.py::test_login_success
```

## Documentation

- Update README.md for user-facing changes
- Add docstrings to new functions/classes
- Update API documentation if endpoints change
- Keep CHANGELOG.md updated

## Project Structure

```
authentitycore/
├── api/              # API endpoints
├── auth/             # Authentication logic
├── controllers/      # Request handlers
├── database/         # Database models and migrations
├── repositories/     # Data access layer
├── services/         # Business logic
├── schemas/          # Pydantic schemas
├── tests/            # Test files
└── ...
```

## Questions?

- Open an issue for questions
- Check existing documentation
- Review existing code for patterns

Thank you for contributing! 🎉

