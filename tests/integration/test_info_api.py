"""
Integration tests for info API endpoints (v1).
"""
import pytest
from uuid import uuid4
from datetime import datetime

from database.models import User, Project, UserToProject, Token
from auth.password_service import get_password_hash
from auth.token_service import generate_token
from config import get_settings
from datetime import timedelta


@pytest.mark.integration
@pytest.mark.api
class TestInfoAPI:
    """Tests for info API endpoints."""
    
    @pytest.mark.asyncio
    async def test_get_user_projects(self, client, db_session):
        """Test getting user's projects."""
        # Create projects
        project1 = Project(
            ID=uuid4(),
            title="Project 1",
            secret=uuid4()
        )
        project2 = Project(
            ID=uuid4(),
            title="Project 2",
            secret=uuid4()
        )
        db_session.add(project1)
        db_session.add(project2)
        await db_session.commit()
        
        # Create user
        user = User(
            ID=uuid4(),
            name="testuser",
            password=get_password_hash("testpass123"),
            project_id=project1.ID,
            active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user)
        await db_session.commit()
        
        # Create UserToProject relationships
        user_to_project1 = UserToProject(
            ID=uuid4(),
            user_id=user.ID,
            project_id=project1.ID,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        user_to_project2 = UserToProject(
            ID=uuid4(),
            user_id=user.ID,
            project_id=project2.ID,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user_to_project1)
        db_session.add(user_to_project2)
        await db_session.commit()
        
        # Create token
        settings = get_settings()
        token_obj = Token(
            ID=uuid4(),
            token=generate_token(),
            user_to_project_id=user_to_project1.ID,
            expires_at=datetime.utcnow() + timedelta(hours=settings.TOKEN_EXPIRE_HOURS),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(token_obj)
        await db_session.commit()
        
        # Get user projects
        response = await client.get(
            "/api/v1/auth/me/projects",
            headers={"Authorization": f"Bearer {token_obj.token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 2
        project_titles = [p["title"] for p in data]
        assert "Project 1" in project_titles
        assert "Project 2" in project_titles
    
    @pytest.mark.asyncio
    async def test_get_project_info(self, client, db_session):
        """Test getting project information."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4()
        )
        db_session.add(project)
        await db_session.commit()
        
        # Get project info
        response = await client.get(
            f"/api/v1/projects/{project.ID}",
            headers={"Authorization": f"Bearer {project.secret}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["ID"] == str(project.ID)
        assert data["title"] == "Test Project"
    
    @pytest.mark.asyncio
    async def test_get_project_groups(self, client, db_session):
        """Test getting project groups."""
        from database.models import UserGroup
        
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4()
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create groups
        for i in range(2):
            group = UserGroup(
                ID=uuid4(),
                project_id=project.ID,
                name=f"Group{i}",
                active=True,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db_session.add(group)
            await db_session.commit()
        
        # Get project groups
        response = await client.get(
            f"/api/v1/projects/{project.ID}/groups",
            headers={"Authorization": f"Bearer {project.secret}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 2

