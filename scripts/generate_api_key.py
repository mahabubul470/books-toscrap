#!/usr/bin/env python
"""Generate a new API key."""

import secrets
import sys
from datetime import datetime, timedelta

from core.logging import get_logger
from database.connection import init_db
from models.api_key import APIKey

logger = get_logger(__name__)


def generate_api_key(name: str, rate_limit: int = 100, expires_days: int = None):
    """
    Generate a new API key.

    Args:
        name: Name/description for the API key
        rate_limit: Requests per hour limit
        expires_days: Number of days until expiration (None for no expiration)

    Returns:
        str: Generated API key
    """
    # Generate secure random key
    key = f"bts_{secrets.token_urlsafe(32)}"

    # Calculate expiration
    expires_at = None
    if expires_days:
        expires_at = datetime.utcnow() + timedelta(days=expires_days)

    # Create API key
    api_key = APIKey(
        key=key,
        name=name,
        rate_limit=rate_limit,
        expires_at=expires_at,
    )

    api_key.save()

    logger.info(
        "api_key_generated",
        name=name,
        rate_limit=rate_limit,
        expires_at=expires_at.isoformat() if expires_at else "never",
    )

    return key


def main():
    """Main function."""
    # Parse command line arguments
    if len(sys.argv) < 2:
        print("Usage: python generate_api_key.py <name> [rate_limit] [expires_days]")
        print("Example: python generate_api_key.py 'My App' 500 30")
        sys.exit(1)

    name = sys.argv[1]
    rate_limit = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    expires_days = int(sys.argv[3]) if len(sys.argv) > 3 else None

    # Initialize database
    init_db()

    # Generate key
    key = generate_api_key(name, rate_limit, expires_days)

    print(f"\nAPI Key Generated Successfully!")
    print(f"Name: {name}")
    print(f"Key: {key}")
    print(f"Rate Limit: {rate_limit} requests/hour")
    print(f"Expires: {expires_days if expires_days else 'Never'}")
    print("\nUse this key in the X-API-Key header for API requests.")


if __name__ == "__main__":
    main()
