"""
Integration tests for users API endpoints (v1).
"""
import pytest
from uuid import uuid4
from datetime import datetime

from database.models import User, Project, UserToProject
from auth.password_service import get_password_hash


@pytest.mark.integration
@pytest.mark.api
class TestUsersAPI:
    """Tests for users API endpoints."""
    
    @pytest.mark.asyncio
    async def test_create_user(self, client, db_session):
        """Test creating a new user."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4()
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create user via API
        response = await client.post(
            f"/api/v1/projects/{project.ID}/users",
            headers={"Authorization": f"Bearer {project.secret}"},
            json={
                "name": "newuser",
                "password": "password123",
                "active": True
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "newuser"
        assert data["project_id"] == str(project.ID)
        assert data["active"] is True
        assert "ID" in data
    
    @pytest.mark.asyncio
    async def test_list_users(self, client, db_session):
        """Test listing users."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4()
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create users
        for i in range(3):
            user = User(
                ID=uuid4(),
                name=f"user{i}",
                password=get_password_hash("pass123"),
                project_id=project.ID,
                active=True,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db_session.add(user)
            await db_session.commit()
            
            # Create UserToProject relationship
            user_to_project = UserToProject(
                ID=uuid4(),
                user_id=user.ID,
                project_id=project.ID,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db_session.add(user_to_project)
            await db_session.commit()
        
        # List users
        response = await client.get(
            f"/api/v1/projects/{project.ID}/users",
            headers={"Authorization": f"Bearer {project.secret}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3
    
    @pytest.mark.asyncio
    async def test_get_user(self, client, db_session):
        """Test getting user details."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4()
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create user
        user = User(
            ID=uuid4(),
            name="testuser",
            password=get_password_hash("pass123"),
            project_id=project.ID,
            active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user)
        await db_session.commit()
        
        # Create UserToProject relationship
        user_to_project = UserToProject(
            ID=uuid4(),
            user_id=user.ID,
            project_id=project.ID,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user_to_project)
        await db_session.commit()
        
        # Get user
        response = await client.get(
            f"/api/v1/projects/{project.ID}/users/{user.ID}",
            headers={"Authorization": f"Bearer {project.secret}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["ID"] == str(user.ID)
        assert data["name"] == "testuser"
    
    @pytest.mark.asyncio
    async def test_update_user(self, client, db_session):
        """Test updating user."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4()
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create user
        user = User(
            ID=uuid4(),
            name="testuser",
            password=get_password_hash("pass123"),
            project_id=project.ID,
            active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user)
        await db_session.commit()
        
        # Create UserToProject relationship
        user_to_project = UserToProject(
            ID=uuid4(),
            user_id=user.ID,
            project_id=project.ID,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user_to_project)
        await db_session.commit()
        
        # Update user
        response = await client.put(
            f"/api/v1/projects/{project.ID}/users/{user.ID}",
            headers={"Authorization": f"Bearer {project.secret}"},
            json={
                "name": "updateduser",
                "active": False
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "updateduser"
        assert data["active"] is False
    
    @pytest.mark.asyncio
    async def test_delete_user(self, client, db_session):
        """Test deleting user."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4()
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create user
        user = User(
            ID=uuid4(),
            name="testuser",
            password=get_password_hash("pass123"),
            project_id=project.ID,
            active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user)
        await db_session.commit()
        
        # Create UserToProject relationship
        user_to_project = UserToProject(
            ID=uuid4(),
            user_id=user.ID,
            project_id=project.ID,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user_to_project)
        await db_session.commit()
        
        # Delete user
        response = await client.delete(
            f"/api/v1/projects/{project.ID}/users/{user.ID}",
            headers={"Authorization": f"Bearer {project.secret}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
    
    @pytest.mark.asyncio
    async def test_list_users_with_search(self, client, db_session):
        """Test listing users with search."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4()
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create users
        for name in ["alice", "bob", "charlie"]:
            user = User(
                ID=uuid4(),
                name=name,
                password=get_password_hash("pass123"),
                project_id=project.ID,
                active=True,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db_session.add(user)
            await db_session.commit()
            
            # Create UserToProject relationship
            user_to_project = UserToProject(
                ID=uuid4(),
                user_id=user.ID,
                project_id=project.ID,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db_session.add(user_to_project)
            await db_session.commit()
        
        # Search users
        response = await client.get(
            f"/api/v1/projects/{project.ID}/users?search=alice",
            headers={"Authorization": f"Bearer {project.secret}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == "alice"

