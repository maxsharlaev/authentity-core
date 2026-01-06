"""
Unit tests for token service.
"""
import pytest
from datetime import datetime, timedelta
from uuid import uuid4
from auth.token_service import generate_token


class TestTokenService:
    """Tests for token generation."""
    
    def test_generate_token(self):
        """Test token generation."""
        token = generate_token()
        
        assert token is not None
        assert len(token) > 0
        assert isinstance(token, str)
    
    def test_generate_token_unique(self):
        """Test that generated tokens are unique."""
        token1 = generate_token()
        token2 = generate_token()
        
        assert token1 != token2
    
    def test_generate_token_length(self):
        """Test that generated tokens have reasonable length."""
        token = generate_token()
        
        # token_urlsafe(64) produces ~86 characters
        assert len(token) >= 80
        assert len(token) <= 100

