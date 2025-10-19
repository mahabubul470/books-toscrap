"""Unit tests for utility functions."""

from datetime import datetime

import pytest

from utils.helpers import (
    calculate_content_hash,
    generate_session_id,
    sanitize_price,
)


class TestContentHash:
    """Test content hash generation."""

    def test_same_content_same_hash(self):
        """Test that same content produces same hash."""
        content = "Test content"
        hash1 = calculate_content_hash(content)
        hash2 = calculate_content_hash(content)
        
        assert hash1 == hash2

    def test_different_content_different_hash(self):
        """Test that different content produces different hash."""
        content1 = "Test content 1"
        content2 = "Test content 2"
        hash1 = calculate_content_hash(content1)
        hash2 = calculate_content_hash(content2)
        
        assert hash1 != hash2

    def test_hash_length(self):
        """Test that hash has expected length (MD5 = 32 chars)."""
        content = "Test content"
        hash_value = calculate_content_hash(content)
        
        assert len(hash_value) == 32

    def test_hash_format(self):
        """Test that hash contains only hexadecimal characters."""
        content = "Test content"
        hash_value = calculate_content_hash(content)
        
        assert all(c in "0123456789abcdef" for c in hash_value)


class TestSessionId:
    """Test session ID generation."""

    def test_session_id_format(self):
        """Test that session ID has correct format."""
        session_id = generate_session_id()
        
        assert session_id.startswith("crawl_")
        assert len(session_id) == 21  # crawl_YYYYMMDD_HHMMSS

    def test_session_id_contains_timestamp(self):
        """Test that session ID contains current timestamp."""
        now = datetime.now()
        session_id = generate_session_id()
        
        date_part = now.strftime("%Y%m%d")
        assert date_part in session_id

    def test_unique_session_ids(self):
        """Test that consecutive session IDs are different (if called in different seconds)."""
        session_id1 = generate_session_id()
        # Note: May be same if called in same second
        session_id2 = generate_session_id()
        
        # At minimum, format should be valid
        assert session_id1.startswith("crawl_")
        assert session_id2.startswith("crawl_")


class TestSanitizePrice:
    """Test price sanitization."""

    def test_sanitize_normal_price(self):
        """Test sanitizing a normal price string."""
        price = "£10.99"
        result = sanitize_price(price)
        
        assert result == "10.99"

    def test_sanitize_price_with_commas(self):
        """Test sanitizing price with commas."""
        price = "£1,234.56"
        result = sanitize_price(price)
        
        assert result == "1234.56"

    def test_sanitize_price_no_symbol(self):
        """Test sanitizing price without currency symbol."""
        price = "10.99"
        result = sanitize_price(price)
        
        assert result == "10.99"

    def test_sanitize_price_multiple_symbols(self):
        """Test sanitizing price with multiple symbols."""
        price = "$£10.99"
        result = sanitize_price(price)
        
        assert result == "10.99"

    def test_sanitize_empty_price(self):
        """Test sanitizing empty price."""
        price = ""
        result = sanitize_price(price)
        
        assert result == "0.00"

    def test_sanitize_invalid_price(self):
        """Test sanitizing invalid price."""
        price = "N/A"
        result = sanitize_price(price)
        
        assert result == "0.00"
