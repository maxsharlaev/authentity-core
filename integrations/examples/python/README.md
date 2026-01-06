# AuthentityCore Python Examples

This directory contains practical examples of using the AuthentityCore Python SDK.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and fill in your configuration:
```bash
cp .env.example .env
```

3. Edit `.env` with your AuthentityCore server details:
- `BASE_URL`: Your AuthentityCore server URL
- `PROJECT_KEY`: Your project key for project-level operations
- `PROJECT_SECRET`: Your project secret UUID for user login
- `PROJECT_ID`: Your project UUID
- `USERNAME` and `PASSWORD`: User credentials for login examples

## Examples

### Simple Examples

- **`01_basic_auth.py`**: Basic authentication and user info
- **`02_permission_check.py`**: Simple permission checking
- **`03_list_resources.py`**: Listing users, groups, and objects

### Advanced Examples

- **`04_user_management.py`**: Complete user management workflow
- **`05_group_management.py`**: Group creation and user assignment
- **`06_permission_management.py`**: Permission assignment and management
- **`07_complete_workflow.py`**: Full workflow combining all features

## Running Examples

```bash
# Simple example
python 01_basic_auth.py

# Advanced example
python 07_complete_workflow.py
```

## Notes

- All examples use environment variables from `.env` file
- Examples are designed to be run independently
- Some examples create test data - be careful in production environments
- Cleanup code is commented out in examples - uncomment to remove test data


