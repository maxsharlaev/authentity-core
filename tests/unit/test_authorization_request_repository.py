"""
Unit tests for authorization request repository.
"""
import pytest
from uuid import uuid4
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

from repositories.authorization_request_repository import AuthorizationRequestRepository
from database.models import (
    AuthorizationRequest, AuthStatus, AuthProviderType, TwoFactorStatus
)


@pytest.mark.unit
@pytest.mark.asyncio
class TestAuthorizationRequestRepository:
    """Tests for authorization request repository."""
    
    async def test_get_by_verification_id(self, db_session):
        """Test getting request by verification_id."""
        repo = AuthorizationRequestRepository(db_session)
        verification_id = uuid4()
        project_id = uuid4()
        
        auth_req = AuthorizationRequest(
            verification_id=verification_id,
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db_session.add(auth_req)
        await db_session.commit()
        
        result = await repo.get_by_verification_id(verification_id)
        
        assert result is not None
        assert result.verification_id == verification_id
        assert result.username == "testuser"
    
    async def test_get_by_verification_id_not_found(self, db_session):
        """Test getting request by non-existent verification_id."""
        repo = AuthorizationRequestRepository(db_session)
        verification_id = uuid4()
        
        result = await repo.get_by_verification_id(verification_id)
        
        assert result is None
    
    async def test_get_pending_by_user(self, db_session):
        """Test getting pending requests for user."""
        repo = AuthorizationRequestRepository(db_session)
        user_id = uuid4()
        project_id = uuid4()
        
        # Create pending request for user
        auth_req1 = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            user_id=user_id,
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db_session.add(auth_req1)
        
        # Create successful request for user (should not be included)
        auth_req2 = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.SUCCESS,
            status2fa=TwoFactorStatus.DISABLED,
            user_id=user_id,
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db_session.add(auth_req2)
        
        # Create pending request for different user (should not be included)
        auth_req3 = AuthorizationRequest(
            verification_id=uuid4(),
            username="otheruser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            user_id=uuid4(),
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db_session.add(auth_req3)
        await db_session.commit()
        
        results = await repo.get_pending_by_user(user_id)
        
        assert len(results) == 1
        assert results[0].verification_id == auth_req1.verification_id
    
    async def test_count_pending_global(self, db_session):
        """Test counting global pending requests."""
        repo = AuthorizationRequestRepository(db_session)
        project_id = uuid4()
        
        # Create 3 pending requests
        for i in range(3):
            auth_req = AuthorizationRequest(
                verification_id=uuid4(),
                username=f"user{i}",
                project_id=project_id,
                provider_type=AuthProviderType.PASSWORD,
                status=AuthStatus.PENDING,
                status2fa=TwoFactorStatus.DISABLED,
                expires_at=datetime.utcnow() + timedelta(minutes=5)
            )
            db_session.add(auth_req)
        
        # Create 2 successful requests (should not be counted)
        for i in range(2):
            auth_req = AuthorizationRequest(
                verification_id=uuid4(),
                username=f"user{i}",
                project_id=project_id,
                provider_type=AuthProviderType.PASSWORD,
                status=AuthStatus.SUCCESS,
                status2fa=TwoFactorStatus.DISABLED,
                expires_at=datetime.utcnow() + timedelta(minutes=5)
            )
            db_session.add(auth_req)
        
        await db_session.commit()
        
        count = await repo.count_pending_global()
        
        assert count == 3
    
    async def test_get_recent_tokens_by_user(self, db_session):
        """Test getting recent successful requests for user."""
        repo = AuthorizationRequestRepository(db_session)
        user_id = uuid4()
        project_id = uuid4()
        
        # Create 2 successful requests in last hour
        for i in range(2):
            auth_req = AuthorizationRequest(
                verification_id=uuid4(),
                username="testuser",
                project_id=project_id,
                provider_type=AuthProviderType.PASSWORD,
                status=AuthStatus.SUCCESS,
                status2fa=TwoFactorStatus.DISABLED,
                user_id=user_id,
                expires_at=datetime.utcnow() + timedelta(minutes=5),
                created_at=datetime.utcnow() - timedelta(minutes=30)
            )
            db_session.add(auth_req)
        
        # Create 1 successful request 2 hours ago (should not be included)
        auth_req_old = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.SUCCESS,
            status2fa=TwoFactorStatus.DISABLED,
            user_id=user_id,
            expires_at=datetime.utcnow() + timedelta(minutes=5),
            created_at=datetime.utcnow() - timedelta(hours=2)
        )
        db_session.add(auth_req_old)
        
        # Create 1 pending request (should not be included)
        auth_req_pending = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            user_id=user_id,
            expires_at=datetime.utcnow() + timedelta(minutes=5),
            created_at=datetime.utcnow() - timedelta(minutes=30)
        )
        db_session.add(auth_req_pending)
        await db_session.commit()
        
        results = await repo.get_recent_tokens_by_user(user_id, hours=1)
        
        assert len(results) == 2
    
    async def test_get_last_token_request(self, db_session):
        """Test getting last token request for user."""
        repo = AuthorizationRequestRepository(db_session)
        user_id = uuid4()
        project_id = uuid4()
        
        # Create requests in order
        auth_req1 = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.SUCCESS,
            status2fa=TwoFactorStatus.DISABLED,
            user_id=user_id,
            expires_at=datetime.utcnow() + timedelta(minutes=5),
            created_at=datetime.utcnow() - timedelta(minutes=10)
        )
        db_session.add(auth_req1)
        
        auth_req2 = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.FAILED,
            status2fa=TwoFactorStatus.DISABLED,
            user_id=user_id,
            expires_at=datetime.utcnow() + timedelta(minutes=5),
            created_at=datetime.utcnow() - timedelta(minutes=5)
        )
        db_session.add(auth_req2)
        
        # Create pending request (should not be included)
        auth_req3 = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            user_id=user_id,
            expires_at=datetime.utcnow() + timedelta(minutes=5),
            created_at=datetime.utcnow()
        )
        db_session.add(auth_req3)
        await db_session.commit()
        
        result = await repo.get_last_token_request(user_id)
        
        assert result is not None
        assert result.verification_id == auth_req2.verification_id
        assert result.status == AuthStatus.FAILED
    
    async def test_delete_expired(self, db_session):
        """Test deleting expired requests."""
        repo = AuthorizationRequestRepository(db_session)
        project_id = uuid4()
        
        # Create expired request
        auth_req_expired = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            expires_at=datetime.utcnow() - timedelta(minutes=5)  # Expired
        )
        db_session.add(auth_req_expired)
        
        # Create non-expired request
        auth_req_valid = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            expires_at=datetime.utcnow() + timedelta(minutes=5)  # Valid
        )
        db_session.add(auth_req_valid)
        await db_session.commit()
        
        deleted = await repo.delete_expired()
        
        assert deleted == 1
        
        # Verify expired was deleted
        result = await repo.get_by_verification_id(auth_req_expired.verification_id)
        assert result is None
        
        # Verify valid still exists
        result = await repo.get_by_verification_id(auth_req_valid.verification_id)
        assert result is not None
    
    async def test_invalidate_expired_pending(self, db_session):
        """Test invalidating expired pending requests."""
        repo = AuthorizationRequestRepository(db_session)
        project_id = uuid4()
        
        # Create expired pending request
        auth_req_expired = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.DISABLED,
            expires_at=datetime.utcnow() - timedelta(minutes=5)  # Expired
        )
        db_session.add(auth_req_expired)
        
        # Create expired successful request (should not be invalidated)
        auth_req_success = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.SUCCESS,
            status2fa=TwoFactorStatus.DISABLED,
            expires_at=datetime.utcnow() - timedelta(minutes=5)  # Expired
        )
        db_session.add(auth_req_success)
        await db_session.commit()
        
        invalidated = await repo.invalidate_expired_pending()
        
        assert invalidated == 1
        
        # Verify pending was invalidated
        await db_session.refresh(auth_req_expired)
        assert auth_req_expired.status == AuthStatus.EXPIRED
        
        # Verify success was not changed
        await db_session.refresh(auth_req_success)
        assert auth_req_success.status == AuthStatus.SUCCESS

