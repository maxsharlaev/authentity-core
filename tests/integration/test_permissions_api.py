"""
Integration tests for permissions API endpoints.
"""
import pytest
from uuid import uuid4
from datetime import datetime

from database.models import (
    User, Project, UserToProject, Token, UserPermissions, UserGroup,
    UserToUserGroup, GroupPermissions, PermissionsType
)
from auth.password_service import get_password_hash
from auth.token_service import create_token


@pytest.mark.integration
@pytest.mark.api
class TestPermissionsAPI:
    """Tests for permissions API endpoints."""
    
    @pytest.mark.asyncio
    async def test_check_permission_success(self, client, db_session):
        """Test checking user permission - success."""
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
            password=get_password_hash("testpass123"),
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
        
        # Create token directly (UserToProject already exists)
        from database.models import Token
        from datetime import timedelta
        from auth.token_service import generate_token
        from config import get_settings
        
        settings = get_settings()
        token_obj = Token(
            ID=uuid4(),
            token=generate_token(),
            user_to_project_id=user_to_project.ID,
            expires_at=datetime.utcnow() + timedelta(hours=settings.TOKEN_EXPIRE_HOURS),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(token_obj)
        await db_session.commit()
        token = token_obj
        
        # Create permission
        entity_id = uuid4()
        user_permission = UserPermissions(
            ID=uuid4(),
            user_id=user.ID,
            project_id=project.ID,
            entity_id=entity_id,
            item_id=None,
            permissions=PermissionsType.READ,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user_permission)
        await db_session.commit()
        
        # Check permission
        response = await client.post(
            "/api/v1/permissions/check",
            headers={"Authorization": f"Bearer {token.token}"},
            json={
                "entity_id": str(entity_id),
                "item_id": None,
                "required_permission": "read"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["has_permission"] is True
        assert str(data["user_id"]) == str(user.ID)
        assert str(data["project_id"]) == str(project.ID)
    
    @pytest.mark.asyncio
    async def test_check_permission_failed(self, client, db_session):
        """Test checking user permission - no permission."""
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
            password=get_password_hash("testpass123"),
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
        
        # Create token using token_service
        from auth.token_service import create_token
        token = await create_token(db_session, user.ID, project.ID)
        await db_session.commit()
        
        # Check permission (no permission granted)
        entity_id = uuid4()
        response = await client.post(
            "/api/v1/permissions/check",
            headers={"Authorization": f"Bearer {token.token}"},
            json={
                "entity_id": str(entity_id),
                "item_id": None,
                "required_permission": "write"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["has_permission"] is False
    
    @pytest.mark.asyncio
    async def test_get_user_permissions(self, client, db_session):
        """Test getting user permissions."""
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
            password=get_password_hash("testpass123"),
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
        
        # Create token directly (UserToProject already exists)
        from database.models import Token
        from datetime import timedelta
        from auth.token_service import generate_token
        from config import get_settings
        
        settings = get_settings()
        token_obj = Token(
            ID=uuid4(),
            token=generate_token(),
            user_to_project_id=user_to_project.ID,
            expires_at=datetime.utcnow() + timedelta(hours=settings.TOKEN_EXPIRE_HOURS),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(token_obj)
        await db_session.commit()
        token = token_obj
        
        # Create permissions
        entity_id = uuid4()
        user_permission = UserPermissions(
            ID=uuid4(),
            user_id=user.ID,
            entity_id=entity_id,
            item_id=None,
            permissions=PermissionsType.READ,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user_permission)
        await db_session.commit()
        
        # Get permissions
        response = await client.get(
            "/api/v1/permissions/me",
            headers={"Authorization": f"Bearer {token.token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        assert any(p["entity_id"] == str(entity_id) for p in data)
    
    @pytest.mark.asyncio
    async def test_get_user_permissions_for_entity(self, client, db_session):
        """Test getting user permissions for specific entity."""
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
            password=get_password_hash("testpass123"),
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
        
        # Create token directly (UserToProject already exists)
        from database.models import Token
        from datetime import timedelta
        from auth.token_service import generate_token
        from config import get_settings
        
        settings = get_settings()
        token_obj = Token(
            ID=uuid4(),
            token=generate_token(),
            user_to_project_id=user_to_project.ID,
            expires_at=datetime.utcnow() + timedelta(hours=settings.TOKEN_EXPIRE_HOURS),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(token_obj)
        await db_session.commit()
        token = token_obj
        
        # Create permission
        entity_id = uuid4()
        user_permission = UserPermissions(
            ID=uuid4(),
            user_id=user.ID,
            project_id=project.ID,
            entity_id=entity_id,
            item_id=None,
            permissions=PermissionsType.READ,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user_permission)
        await db_session.commit()
        
        # Get permissions for entity
        response = await client.get(
            f"/api/v1/permissions/me?entity_id={entity_id}",
            headers={"Authorization": f"Bearer {token.token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        assert all(p["entity_id"] == str(entity_id) for p in data)
    
    @pytest.mark.asyncio
    async def test_check_permission_group_permission(self, client, db_session):
        """Test checking permission from group."""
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
            password=get_password_hash("testpass123"),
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
        
        # Add user to group
        user_to_group = UserToUserGroup(
            ID=uuid4(),
            user_id=user.ID,
            group_id=group.ID,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user_to_group)
        await db_session.commit()
        
        # Create group permission
        entity_id = uuid4()
        group_permission = GroupPermissions(
            ID=uuid4(),
            group_id=group.ID,
            entity_id=entity_id,
            item_id=None,
            permissions=PermissionsType.WRITE,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(group_permission)
        await db_session.commit()
        
        # Create token using token_service
        from auth.token_service import create_token
        token = await create_token(db_session, user.ID, project.ID)
        await db_session.commit()
        
        # Check permission (should have write from group)
        response = await client.post(
            "/api/v1/permissions/check",
            headers={"Authorization": f"Bearer {token.token}"},
            json={
                "entity_id": str(entity_id),
                "item_id": None,
                "required_permission": "write"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["has_permission"] is True

