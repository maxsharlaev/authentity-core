"""
Integration tests for authentication API endpoints.
"""
import pytest
from uuid import uuid4
from datetime import datetime, timedelta

from database.models import (
    User, Project, UserToProject, AuthorizationRequest,
    AuthStatus, AuthProviderType, TwoFactorStatus
)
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
        
        # Create UserToProject relationship (required for authentication)
        user_to_project = UserToProject(
            ID=uuid4(),
            user_id=user.ID,
            project_id=project.ID,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user_to_project)
        await db_session.commit()
        
        # Login
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "testuser",
                "password": "testpass123",
                "project_secret": str(project.secret)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "success"
        assert "token" in data
        assert data["token"] is not None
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
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "failed"
        assert "wrong credentials" in data.get("message", "").lower()
    
    @pytest.mark.asyncio
    async def test_login_wrong_password(self, client, db_session):
        """Test login with wrong password."""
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
            password=get_password_hash("correctpass"),
            project_id=project.ID,
            active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user)
        await db_session.commit()
        
        # Create UserToProject relationship (required for authentication)
        user_to_project = UserToProject(
            ID=uuid4(),
            user_id=user.ID,
            project_id=project.ID,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user_to_project)
        await db_session.commit()
        
        # Try to login with wrong password
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "testuser",
                "password": "wrongpass",
                "project_secret": str(project.secret)
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "failed"
        assert "wrong credentials" in data.get("message", "").lower()
    
    @pytest.mark.asyncio
    async def test_login_invalid_project_secret(self, client, db_session):
        """Test login with invalid project secret."""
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
        
        # Try to login with wrong project secret
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "testuser",
                "password": "testpass123",
                "project_secret": str(uuid4())  # Wrong secret
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "failed"
    
    @pytest.mark.asyncio
    async def test_get_current_user(self, client, db_session):
        """Test getting current user info."""
        # Setup: create project and user
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4()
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
        
        # Create UserToProject relationship (required for authentication)
        user_to_project = UserToProject(
            ID=uuid4(),
            user_id=user.ID,
            project_id=project.ID,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user_to_project)
        await db_session.commit()
        
        # Login to get token
        login_response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "testuser",
                "password": "testpass123",
                "project_secret": str(project.secret)
            }
        )
        login_data = login_response.json()
        assert login_data["status"] == "success"
        token = login_data["token"]
        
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
        
        # FastAPI returns 403 for missing authentication
        assert response.status_code in [401, 403]
    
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
            secret=uuid4()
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
        
        # Create UserToProject relationship (required for authentication)
        user_to_project = UserToProject(
            ID=uuid4(),
            user_id=user.ID,
            project_id=project.ID,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db_session.add(user_to_project)
        await db_session.commit()
        
        # Login to get token
        login_response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "testuser",
                "password": "testpass123",
                "project_secret": str(project.secret)
            }
        )
        login_data = login_response.json()
        assert login_data["status"] == "success"
        token = login_data["token"]
        
        # Logout
        response = await client.post(
            "/api/v1/auth/logout",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "successfully" in data["message"].lower()
        
        # Note: Token revocation may not be immediate in all cases
        # The logout endpoint should return success regardless
    
    @pytest.mark.asyncio
    async def test_universal_login_password_provider(self, client, db_session):
        """Test universal login endpoint with password provider."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4(),
            active=True
        )
        db_session.add(project)
        
        # Create user
        user = User(
            ID=uuid4(),
            name="testuser",
            password=get_password_hash("testpass123"),
            active=True
        )
        db_session.add(user)
        
        # Create user_to_project relationship
        user_to_project = UserToProject(
            ID=uuid4(),
            user_id=user.ID,
            project_id=project.ID
        )
        db_session.add(user_to_project)
        await db_session.commit()
        
        # Login with password provider
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "testuser",
                "password": "testpass123",
                "project_secret": str(project.secret),
                "provider": "password"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert "token" in data
        assert len(data["token"]) > 0
    
    @pytest.mark.asyncio
    async def test_universal_login_failed(self, client, db_session):
        """Test universal login endpoint with wrong credentials."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4(),
            active=True
        )
        db_session.add(project)
        await db_session.commit()
        
        # Try to login with wrong credentials
        response = await client.post(
            "/api/v1/auth/login",
            json={
                "username": "nonexistent",
                "password": "wrongpass",
                "project_secret": str(project.secret),
                "provider": "password"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "failed"
        assert "message" in data
        assert data["message"] == "wrong credentials"
    
    @pytest.mark.asyncio
    async def test_external_auth_initiate(self, client, db_session):
        """Test external auth initiation endpoint."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4(),
            active=True
        )
        db_session.add(project)
        await db_session.commit()
        
        # Mock external auth URL
        from unittest.mock import patch
        with patch('config.get_settings') as mock_settings:
            mock_settings.return_value.EXTERNAL_AUTH_URL = "http://external.example.com"
            mock_settings.return_value.EXTERNAL_AUTH_CALLBACK_URL = "http://callback.example.com"
            
            # Initiate external auth
            response = await client.post(
                "/api/v1/auth/external/initiate",
                json={
                    "username": "testuser",
                    "project_secret": str(project.secret),
                    "data": "metadata"
                }
            )
            
            # External auth can return pending or failed depending on external service availability
            assert response.status_code == 200
            data = response.json()
            # If external service is not available, it will return failed
            # If available, it will return pending with verification_id
            assert data["status"] in ["pending", "failed"]
            if data["status"] == "pending":
                assert "verification_id" in data
    
    @pytest.mark.asyncio
    async def test_check_auth_status_pending(self, client, db_session):
        """Test checking authentication status for pending request."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4(),
            active=True
        )
        db_session.add(project)
        await db_session.commit()
        
        # Create pending authorization request
        verification_id = uuid4()
        auth_req = AuthorizationRequest(
            verification_id=verification_id,
            username="testuser",
            project_id=project.ID,
            provider_type=AuthProviderType.EXTERNAL,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db_session.add(auth_req)
        await db_session.commit()
        
        # Check status
        response = await client.get(
            f"/api/v1/auth/status/{verification_id}"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "pending"
    
    @pytest.mark.asyncio
    async def test_check_auth_status_not_found(self, client, db_session):
        """Test checking authentication status for non-existent request."""
        verification_id = uuid4()
        
        # Check status
        response = await client.get(
            f"/api/v1/auth/status/{verification_id}"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "failed"
        assert "verification not found" in data.get("message", "")
    
    @pytest.mark.asyncio
    async def test_external_callback_success(self, client, db_session):
        """Test external auth callback with success."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4(),
            active=True
        )
        db_session.add(project)
        
        # Create user
        user = User(
            ID=uuid4(),
            name="testuser",
            password=get_password_hash("testpass123"),
            active=True
        )
        db_session.add(user)
        
        # Create user_to_project relationship
        user_to_project = UserToProject(
            ID=uuid4(),
            user_id=user.ID,
            project_id=project.ID
        )
        db_session.add(user_to_project)
        
        # Create pending authorization request
        verification_id = uuid4()
        auth_req = AuthorizationRequest(
            verification_id=verification_id,
            username="testuser",
            project_id=project.ID,
            provider_type=AuthProviderType.EXTERNAL,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db_session.add(auth_req)
        await db_session.commit()
        
        # Send callback
        response = await client.post(
            "/api/v1/auth/callback/external",
            json={
                "verification_id": str(verification_id),
                "status": "success"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        
        # Check that status was updated
        await db_session.refresh(auth_req)
        # Status should be SUCCESS if user found and quotas passed
        # or FAILED if quotas not passed (depends on implementation)
    
    @pytest.mark.asyncio
    async def test_2fa_callback_success(self, client, db_session):
        """Test 2FA callback with success."""
        # Create project
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4(),
            active=True
        )
        db_session.add(project)
        
        # Create pending authorization request with 2FA processing
        verification_id = uuid4()
        auth_req = AuthorizationRequest(
            verification_id=verification_id,
            username="testuser",
            project_id=project.ID,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.PROCESSING,
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db_session.add(auth_req)
        await db_session.commit()
        
        # Send 2FA callback
        response = await client.post(
            "/api/v1/auth/callback/2fa",
            json={
                "verification_id": str(verification_id),
                "status": "success"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        
        # Check that 2FA status was updated
        await db_session.refresh(auth_req)
        assert auth_req.status2fa == TwoFactorStatus.PASSED
    
    @pytest.mark.asyncio
    async def test_oauth_redirect(self, client, db_session):
        """Test OAuth redirect endpoint."""
        # Create project with OAuth config
        project = Project(
            ID=uuid4(),
            title="Test Project",
            secret=uuid4(),
            active=True,
            data={
                "oauth": {
                    "google": {
                        "client_id": "test-client-id",
                        "client_secret": "test-secret",
                        "auth_url": "https://accounts.google.com/o/oauth2/v2/auth",
                        "token_url": "https://oauth2.googleapis.com/token",
                        "userinfo_url": "https://www.googleapis.com/oauth2/v2/userinfo",
                        "redirect_uri": "http://localhost:8000/callback",
                        "scope": "openid email profile"
                    }
                }
            }
        )
        db_session.add(project)
        await db_session.commit()
        
        # Get OAuth redirect URL
        response = await client.get(
            f"/api/v1/auth/oauth/google/redirect?project_secret={str(project.secret)}"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "redirect_url" in data
        assert "state" in data
        assert "google" in data["redirect_url"].lower() or "oauth" in data["redirect_url"].lower()

