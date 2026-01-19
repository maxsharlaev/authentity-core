"""
Unit tests for auth provider service.
"""
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from uuid import uuid4
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

from services.auth_provider_service import AuthProviderService
from database.models import (
    User, Project, AuthorizationRequest,
    AuthProviderType, AuthStatus, TwoFactorStatus, UserToProject
)
from repositories.user_repository import UserRepository
from repositories.project_repository import ProjectRepository
from auth.password_service import get_password_hash


@pytest.mark.unit
@pytest.mark.asyncio
class TestAuthProviderService:
    """Tests for auth provider service."""
    
    async def test_authenticate_password_success(self, db_session):
        """Test successful password authentication."""
        service = AuthProviderService(db_session)
        project_id = uuid4()
        user_id = uuid4()
        
        # Create project
        project = Project(
            ID=project_id,
            title="Test Project",
            secret=uuid4(),
            active=True
        )
        db_session.add(project)
        
        # Create user
        user = User(
            ID=user_id,
            name="testuser",
            password=get_password_hash("testpass123"),
            active=True
        )
        db_session.add(user)
        
        # Create user_to_project relationship
        user_to_project = UserToProject(
            ID=uuid4(),
            user_id=user_id,
            project_id=project_id
        )
        db_session.add(user_to_project)
        await db_session.commit()
        
        # Create auth request
        auth_request = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db_session.add(auth_request)
        await db_session.commit()
        
        # Authenticate
        result_user, error = await service.authenticate_password(
            "testuser", "testpass123", project_id, auth_request
        )
        
        assert result_user is not None
        assert result_user.ID == user_id
        assert error is None
    
    async def test_authenticate_password_wrong_username(self, db_session):
        """Test password authentication with wrong username."""
        service = AuthProviderService(db_session)
        project_id = uuid4()
        
        auth_request = AuthorizationRequest(
            verification_id=uuid4(),
            username="nonexistent",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db_session.add(auth_request)
        await db_session.commit()
        
        result_user, error = await service.authenticate_password(
            "nonexistent", "testpass123", project_id, auth_request
        )
        
        assert result_user is None
        assert error == "wrong credentials"
    
    async def test_authenticate_password_wrong_password(self, db_session):
        """Test password authentication with wrong password."""
        service = AuthProviderService(db_session)
        project_id = uuid4()
        user_id = uuid4()
        
        # Create project
        project = Project(ID=project_id, title="Test Project", secret=uuid4(), active=True)
        db_session.add(project)
        
        # Create user
        user = User(
            ID=user_id,
            name="testuser",
            password=get_password_hash("correctpass"),
            active=True
        )
        db_session.add(user)
        await db_session.commit()
        
        auth_request = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db_session.add(auth_request)
        await db_session.commit()
        
        result_user, error = await service.authenticate_password(
            "testuser", "wrongpass", project_id, auth_request
        )
        
        assert result_user is None
        assert error == "wrong credentials"
    
    async def test_authenticate_password_inactive_user(self, db_session):
        """Test password authentication with inactive user."""
        service = AuthProviderService(db_session)
        project_id = uuid4()
        user_id = uuid4()
        
        # Create project
        project = Project(ID=project_id, title="Test Project", secret=uuid4(), active=True)
        db_session.add(project)
        
        # Create inactive user
        user = User(
            ID=user_id,
            name="testuser",
            password=get_password_hash("testpass123"),
            active=False  # Inactive
        )
        db_session.add(user)
        await db_session.commit()
        
        auth_request = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db_session.add(auth_request)
        await db_session.commit()
        
        result_user, error = await service.authenticate_password(
            "testuser", "testpass123", project_id, auth_request
        )
        
        assert result_user is None
        assert error == "wrong credentials"
    
    @pytest.mark.skipif(
        not hasattr(__import__('httpx'), 'AsyncClient'),
        reason="httpx not available"
    )
    @patch('services.auth_provider_service.httpx')
    async def test_initiate_external_success(self, mock_httpx, db_session):
        """Test successful external auth initiation."""
        service = AuthProviderService(db_session)
        project_id = uuid4()
        
        # Mock httpx client
        mock_client = AsyncMock()
        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        mock_client.post.return_value = mock_response
        mock_httpx.AsyncClient.return_value.__aenter__.return_value = mock_client
        
        # Create auth request
        auth_request = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.EXTERNAL,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db_session.add(auth_request)
        await db_session.commit()
        
        # Mock settings
        with patch('services.auth_provider_service.settings') as mock_settings:
            mock_settings.EXTERNAL_AUTH_URL = "http://external-auth.example.com"
            mock_settings.EXTERNAL_AUTH_CALLBACK_URL = "http://callback.example.com"
            
            success, error = await service.initiate_external(
                "testuser", "metadata", project_id, auth_request
            )
            
            assert success is True
            assert error is None
            mock_client.post.assert_called_once()

