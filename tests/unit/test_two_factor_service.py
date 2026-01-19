"""
Unit tests for two-factor authentication service.
"""
import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from uuid import uuid4
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

from services.two_factor_service import TwoFactorService
from database.models import AuthorizationRequest, TwoFactorStatus, AuthStatus, AuthProviderType


@pytest.mark.unit
@pytest.mark.asyncio
class TestTwoFactorService:
    """Tests for two-factor authentication service."""
    
    async def test_is_enabled_when_disabled(self, db_session):
        """Test is_enabled when 2FA is disabled."""
        service = TwoFactorService(db_session)
        
        with patch('services.two_factor_service.settings') as mock_settings:
            mock_settings.AUTH_2FA_ENABLED = False
            mock_settings.AUTH_2FA_URL = None
            
            assert service.is_enabled() is False
    
    async def test_is_enabled_when_enabled(self, db_session):
        """Test is_enabled when 2FA is enabled."""
        service = TwoFactorService(db_session)
        
        with patch('services.two_factor_service.settings') as mock_settings:
            mock_settings.AUTH_2FA_ENABLED = True
            mock_settings.AUTH_2FA_URL = "http://2fa.example.com"
            
            assert service.is_enabled() is True
    
    async def test_is_enabled_when_url_missing(self, db_session):
        """Test is_enabled when enabled but URL is missing."""
        service = TwoFactorService(db_session)
        
        with patch('services.two_factor_service.settings') as mock_settings:
            mock_settings.AUTH_2FA_ENABLED = True
            mock_settings.AUTH_2FA_URL = None
            
            assert service.is_enabled() is False
    
    @pytest.mark.skipif(
        not hasattr(__import__('httpx'), 'AsyncClient'),
        reason="httpx not available"
    )
    @patch('services.two_factor_service.httpx')
    async def test_initiate_2fa_success(self, mock_httpx, db_session):
        """Test successful 2FA initiation."""
        service = TwoFactorService(db_session)
        project_id = uuid4()
        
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
        
        # Mock httpx client
        mock_client = AsyncMock()
        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        mock_client.post.return_value = mock_response
        mock_httpx.AsyncClient.return_value.__aenter__.return_value = mock_client
        
        # Mock settings
        with patch('services.two_factor_service.settings') as mock_settings:
            mock_settings.AUTH_2FA_ENABLED = True
            mock_settings.AUTH_2FA_URL = "http://2fa.example.com"
            mock_settings.AUTH_2FA_CALLBACK_URL = "http://callback.example.com"
            
            success, error = await service.initiate_2fa(auth_request)
            
            assert success is True
            assert error is None
            assert auth_request.status2fa == TwoFactorStatus.PROCESSING
            mock_client.post.assert_called_once()
    
    async def test_initiate_2fa_when_disabled(self, db_session):
        """Test 2FA initiation when 2FA is disabled."""
        service = TwoFactorService(db_session)
        project_id = uuid4()
        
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
        
        with patch('services.two_factor_service.settings') as mock_settings:
            mock_settings.AUTH_2FA_ENABLED = False
            
            success, error = await service.initiate_2fa(auth_request)
            
            assert success is True
            assert error is None
            # Status should remain DISABLED
            assert auth_request.status2fa == TwoFactorStatus.DISABLED
    
    async def test_handle_2fa_callback_success(self, db_session):
        """Test successful 2FA callback handling."""
        service = TwoFactorService(db_session)
        project_id = uuid4()
        verification_id = uuid4()
        
        # Create auth request with PROCESSING status
        auth_request = AuthorizationRequest(
            verification_id=verification_id,
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.PROCESSING,
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db_session.add(auth_request)
        await db_session.commit()
        
        # Handle success callback
        result = await service.handle_2fa_callback(verification_id, "success")
        
        assert result is True
        await db_session.refresh(auth_request)
        assert auth_request.status2fa == TwoFactorStatus.PASSED
    
    async def test_handle_2fa_callback_failed(self, db_session):
        """Test failed 2FA callback handling."""
        service = TwoFactorService(db_session)
        project_id = uuid4()
        verification_id = uuid4()
        
        # Create auth request with PROCESSING status
        auth_request = AuthorizationRequest(
            verification_id=verification_id,
            username="testuser",
            project_id=project_id,
            provider_type=AuthProviderType.PASSWORD,
            status=AuthStatus.PENDING,
            status2fa=TwoFactorStatus.PROCESSING,
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )
        db_session.add(auth_request)
        await db_session.commit()
        
        # Handle failed callback
        result = await service.handle_2fa_callback(verification_id, "failed")
        
        assert result is True
        await db_session.refresh(auth_request)
        assert auth_request.status2fa == TwoFactorStatus.FAILED
    
    async def test_handle_2fa_callback_not_found(self, db_session):
        """Test 2FA callback handling when request not found."""
        service = TwoFactorService(db_session)
        verification_id = uuid4()
        
        # Try to handle callback for non-existent request
        result = await service.handle_2fa_callback(verification_id, "success")
        
        assert result is False

