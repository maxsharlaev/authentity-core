"""
Integration tests for groups API endpoints (v1).
"""
import pytest
from uuid import uuid4
from datetime import datetime

from database.models import User, Project, UserToProject, UserGroup
from auth.password_service import get_password_hash


@pytest.mark.integration
@pytest.mark.api
class TestGroupsAPI:
    """Tests for groups API endpoints."""
    
    @pytest.mark.asyncio
    async def test_create_group(self, client, db_session):
        """Test creating a new group."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4()
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create group via API
        response = await client.post(
            f"/api/v1/projects/{project.ID}/groups",
            headers={"Authorization": f"Bearer {project.secret}"},
            json={
                "name": "Developers",
                "active": True
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Developers"
        assert data["project_id"] == str(project.ID)
        assert data["active"] is True
    
    @pytest.mark.asyncio
    async def test_list_groups(self, client, db_session):
        """Test listing groups."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4()
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create groups
        for i in range(3):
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
        
        # List groups
        response = await client.get(
            f"/api/v1/projects/{project.ID}/groups",
            headers={"Authorization": f"Bearer {project.secret}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 3
    
    @pytest.mark.asyncio
    async def test_get_group(self, client, db_session):
        """Test getting group details."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4()
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create group
        group = UserGroup(
            ID=uuid4(),
            project_id=project.ID,
            name="Test Group",
            active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(group)
        await db_session.commit()
        
        # Get group
        response = await client.get(
            f"/api/v1/projects/{project.ID}/groups/{group.ID}",
            headers={"Authorization": f"Bearer {project.secret}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["ID"] == str(group.ID)
        assert data["name"] == "Test Group"
    
    @pytest.mark.asyncio
    async def test_update_group(self, client, db_session):
        """Test updating group."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4()
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create group
        group = UserGroup(
            ID=uuid4(),
            project_id=project.ID,
            name="Test Group",
            active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(group)
        await db_session.commit()
        
        # Update group
        response = await client.put(
            f"/api/v1/projects/{project.ID}/groups/{group.ID}",
            headers={"Authorization": f"Bearer {project.secret}"},
            json={
                "name": "Updated Group",
                "active": False
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Group"
        assert data["active"] is False
    
    @pytest.mark.asyncio
    async def test_delete_group(self, client, db_session):
        """Test deleting group."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4()
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create group
        group = UserGroup(
            ID=uuid4(),
            project_id=project.ID,
            name="Test Group",
            active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(group)
        await db_session.commit()
        
        # Delete group
        response = await client.delete(
            f"/api/v1/projects/{project.ID}/groups/{group.ID}",
            headers={"Authorization": f"Bearer {project.secret}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data

