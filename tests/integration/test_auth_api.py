"""
Integration tests for authentication API endpoints.
"""
import pytest
from uuid import uuid4
from datetime import datetime

from database.models import User, Project
from auth.password_service import get_password_hash


@pytest.mark.integration
@pytest.mark.api
class TestAuthAPI:
    """Tests for authentication API endpoints."""
    
    @pytest.mark.asyncio
    async def test_login_success(self, client, db_session):
        """Test successful user login."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=str(uuid4())
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create user
        user = User(
            ID=uuid4(),
            name="testuser",
            password=get_password_hash("testpass123"),
            project_id=project.ID,
            active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user)
        await db_session.commit()
        
        # Login
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "testuser",
                "password": "testpass123",
                "project_secret": project.secret
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "token" in data
        assert "expires_at" in data
        assert len(data["token"]) > 0
    
    @pytest.mark.asyncio
    async def test_login_invalid_credentials(self, client, db_session):
        """Test login with invalid credentials."""
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "nonexistent",
                "password": "wrongpass",
                "project_secret": str(uuid4())
            }
        )
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_login_wrong_password(self, client, db_session):
        """Test login with wrong password."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=str(uuid4())
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create user
        user = User(
            ID=uuid4(),
            name="testuser",
            password=get_password_hash("correctpass"),
            project_id=project.ID,
            active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user)
        await db_session.commit()
        
        # Try to login with wrong password
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "testuser",
                "password": "wrongpass",
                "project_secret": project.secret
            }
        )
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_login_invalid_project_secret(self, client, db_session):
        """Test login with invalid project secret."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=str(uuid4())
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create user
        user = User(
            ID=uuid4(),
            name="testuser",
            password=get_password_hash("testpass123"),
            project_id=project.ID,
            active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user)
        await db_session.commit()
        
        # Try to login with wrong project secret
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "testuser",
                "password": "testpass123",
                "project_secret": str(uuid4())  # Wrong secret
            }
        )
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_get_current_user(self, client, db_session):
        """Test getting current user info."""
        # Setup: create project and user
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=str(uuid4())
        )
        db_session.add(project)
        await db_session.commit()
        
        user = User(
            ID=uuid4(),
            name="testuser",
            password=get_password_hash("testpass123"),
            project_id=project.ID,
            active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user)
        await db_session.commit()
        
        # Login to get token
        login_response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "testuser",
                "password": "testpass123",
                "project_secret": project.secret
            }
        )
        token = login_response.json()["token"]
        
        # Get current user
        response = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "testuser"
        assert data["ID"] == str(user.ID)
        assert data["project_id"] == str(project.ID)
    
    @pytest.mark.asyncio
    async def test_get_current_user_no_token(self, client):
        """Test getting current user without token."""
        response = await client.get("/api/v1/auth/me")
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_get_current_user_invalid_token(self, client):
        """Test getting current user with invalid token."""
        response = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid-token-12345"}
        )
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_logout(self, client, db_session):
        """Test user logout."""
        # Setup: create project and user
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=str(uuid4())
        )
        db_session.add(project)
        await db_session.commit()
        
        user = User(
            ID=uuid4(),
            name="testuser",
            password=get_password_hash("testpass123"),
            project_id=project.ID,
            active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user)
        await db_session.commit()
        
        # Login to get token
        login_response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "testuser",
                "password": "testpass123",
                "project_secret": project.secret
            }
        )
        token = login_response.json()["token"]
        
        # Logout
        response = await client.post(
            "/api/v1/auth/logout",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        
        # Try to use token after logout
        response = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 401

