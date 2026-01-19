"""
Unit tests for quota service.
"""
import pytest
from datetime import datetime, timedelta
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession

from services.quota_service import QuotaService
from database.models import AuthorizationRequest, AuthStatus, AuthProviderType, TwoFactorStatus
from repositories.authorization_request_repository import AuthorizationRequestRepository


@pytest.mark.unit
@pytest.mark.asyncio
class TestQuotaService:
    """Tests for quota service."""
    
    async def test_check_pending_quota_under_limit(self, db_session):
        """Test pending quota check when under limit."""
        service = QuotaService(db_session)
        
        # Create some pending requests (under default limit of 100)
        for i in range(5):
            auth_req = AuthorizationRequest(
                verification_id=uuid4(),
                username=f"user{i}",
                project_id=uuid4(),
                provider_type=AuthProviderType.PASSWORD,
                status=AuthStatus.PENDING,
                status2fa=TwoFactorStatus.DISABLED,
                expires_at=datetime.utcnow() + timedelta(minutes=5)
            )
            db_session.add(auth_req)
        await db_session.commit()
        
        allowed, error = await service.check_pending_quota()
        assert allowed is True
        assert error is None
    
    async def test_check_pending_quota_at_limit(self, db_session):
        """Test pending quota check when at limit."""
        service = QuotaService(db_session)
        
        # Create 100 pending requests (at default limit)
        for i in range(100):
            auth_req = AuthorizationRequest(
                verification_id=uuid4(),
                username=f"user{i}",
                project_id=uuid4(),
                provider_type=AuthProviderType.PASSWORD,
                status=AuthStatus.PENDING,
                status2fa=TwoFactorStatus.DISABLED,
                expires_at=datetime.utcnow() + timedelta(minutes=5)
            )
            db_session.add(auth_req)
        await db_session.commit()
        
        allowed, error = await service.check_pending_quota()
        assert allowed is False
        assert error == "quota reached"
    
    async def test_check_token_request_quota_no_previous_request(self, db_session):
        """Test token request quota when user has no previous requests."""
        service = QuotaService(db_session)
        user_id = uuid4()
        
        allowed, error = await service.check_token_request_quota(user_id)
        assert allowed is True
        assert error is None
    
    async def test_check_token_request_quota_within_time_limit(self, db_session):
        """Test token request quota when within time limit."""
        service = QuotaService(db_session)
        user_id = uuid4()
        project_id = uuid4()
        
        # Create a recent successful request (10 seconds ago)
        auth_req = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.SUCCESS,
            status2fa=TwoFactorStatus.DISABLED,
            user_id=user_id,
            expires_at=datetime.utcnow() + timedelta(minutes=5),
            created_at=datetime.utcnow() - timedelta(seconds=10)
        )
        db_session.add(auth_req)
        await db_session.commit()
        
        allowed, error = await service.check_token_request_quota(user_id)
        assert allowed is False
        assert error == "quota reached"
    
    async def test_check_token_request_quota_after_time_limit(self, db_session):
        """Test token request quota when after time limit."""
        service = QuotaService(db_session)
        user_id = uuid4()
        project_id = uuid4()
        
        # Create an old successful request (2 minutes ago)
        auth_req = AuthorizationRequest(
            verification_id=uuid4(),
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.SUCCESS,
            status2fa=TwoFactorStatus.DISABLED,
            user_id=user_id,
            expires_at=datetime.utcnow() + timedelta(minutes=5),
            created_at=datetime.utcnow() - timedelta(minutes=2)
        )
        db_session.add(auth_req)
        await db_session.commit()
        
        allowed, error = await service.check_token_request_quota(user_id)
        assert allowed is True
        assert error is None
    
    async def test_check_tokens_per_hour_quota_under_limit(self, db_session):
        """Test tokens per hour quota when under limit."""
        service = QuotaService(db_session)
        user_id = uuid4()
        project_id = uuid4()
        
        # Create 2 successful requests in last hour (under default limit of 3)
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
        await db_session.commit()
        
        allowed, error = await service.check_tokens_per_hour_quota(user_id)
        assert allowed is True
        assert error is None
    
    async def test_check_tokens_per_hour_quota_at_limit(self, db_session):
        """Test tokens per hour quota when at limit."""
        service = QuotaService(db_session)
        user_id = uuid4()
        project_id = uuid4()
        
        # Create 3 successful requests in last hour (at default limit)
        for i in range(3):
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
        await db_session.commit()
        
        allowed, error = await service.check_tokens_per_hour_quota(user_id)
        assert allowed is False
        assert error == "quota reached"
    
    async def test_check_tokens_per_hour_quota_old_requests(self, db_session):
        """Test tokens per hour quota with old requests (outside 1 hour window)."""
        service = QuotaService(db_session)
        user_id = uuid4()
        project_id = uuid4()
        
        # Create 3 successful requests, but 2 hours ago (outside window)
        for i in range(3):
            auth_req = AuthorizationRequest(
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
            db_session.add(auth_req)
        await db_session.commit()
        
        allowed, error = await service.check_tokens_per_hour_quota(user_id)
        assert allowed is True
        assert error is None

