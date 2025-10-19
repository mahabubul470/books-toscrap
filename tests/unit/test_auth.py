"""Unit tests for authentication module."""

from datetime import datetime, timedelta

import pytest
from fastapi import HTTPException

from api.auth import verify_api_key
from models.api_key import APIKey


class TestVerifyAPIKey:
    """Test API key verification."""

    @pytest.mark.asyncio
    async def test_missing_api_key(self):
        """Test that missing API key raises HTTPException."""
        with pytest.raises(HTTPException) as exc_info:
            await verify_api_key("")
        
        assert exc_info.value.status_code == 403

    @pytest.mark.asyncio
    async def test_invalid_api_key_format(self):
        """Test that invalid API key format is rejected."""
        with pytest.raises(HTTPException) as exc_info:
            await verify_api_key("invalid_key")
        
        assert exc_info.value.status_code == 403

    @pytest.mark.skip(reason="Requires database connection")
    @pytest.mark.asyncio
    async def test_valid_api_key(self):
        """Test that valid API key is accepted."""
        # This test would need a real database with a valid key
        valid_key = "bts_test_valid_key_123"
        result = await verify_api_key(valid_key)
        assert result == valid_key

    @pytest.mark.skip(reason="Requires database connection")
    @pytest.mark.asyncio
    async def test_inactive_api_key(self):
        """Test that inactive API key is rejected."""
        with pytest.raises(HTTPException) as exc_info:
            await verify_api_key("bts_inactive_key_123")
        
        assert exc_info.value.status_code == 403

    @pytest.mark.skip(reason="Requires database connection")
    @pytest.mark.asyncio
    async def test_expired_api_key(self):
        """Test that expired API key is rejected."""
        with pytest.raises(HTTPException) as exc_info:
            await verify_api_key("bts_expired_key_123")
        
        assert exc_info.value.status_code == 403


class TestAPIKeyGeneration:
    """Test API key generation logic."""

    def test_api_key_format(self):
        """Test that generated API keys have correct format."""
        from utils.helpers import generate_api_key
        
        key = generate_api_key()
        
        assert key.startswith("bts_")
        assert len(key) > 20  # Should be long enough for security

    def test_unique_api_keys(self):
        """Test that generated API keys are unique."""
        from utils.helpers import generate_api_key
        
        key1 = generate_api_key()
        key2 = generate_api_key()
        
        assert key1 != key2

    def test_api_key_characters(self):
        """Test that API keys contain valid characters."""
        from utils.helpers import generate_api_key
        
        key = generate_api_key()
        # Remove the 'bts_' prefix
        key_body = key[4:]
        
        # Should contain alphanumeric and some special chars
        assert all(c.isalnum() or c in '-_' for c in key_body)
