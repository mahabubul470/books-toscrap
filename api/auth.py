"""API authentication module."""

from datetime import datetime
from typing import Optional

from fastapi import Header, HTTPException, status

from core.config import settings
from core.logging import get_logger
from models.api_key import APIKey

logger = get_logger(__name__)


async def verify_api_key(x_api_key: str = Header(..., description="API Key")) -> str:
    """
    Verify API key from request header.

    Args:
        x_api_key: API key from X-API-Key header

    Returns:
        Validated API key

    Raises:
        HTTPException: If API key is invalid or inactive
    """
    # Check against configured API keys
    if x_api_key in settings.api_keys:
        logger.info("api_key_validated", key=x_api_key[:8] + "...")
        return x_api_key

    # Check against database API keys
    try:
        api_key = APIKey.objects(key=x_api_key, is_active=True).first()

        if not api_key:
            logger.warning("invalid_api_key_attempt", key=x_api_key[:8] + "...")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or inactive API key",
            )

        # Check if key has expired
        if api_key.expires_at and api_key.expires_at < datetime.utcnow():
            logger.warning("expired_api_key_attempt", key=x_api_key[:8] + "...")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="API key has expired",
            )

        # Update usage statistics
        api_key.total_requests += 1
        api_key.last_used = datetime.utcnow()
        api_key.save()

        logger.info("api_key_validated", key=x_api_key[:8] + "...", name=api_key.name)
        return x_api_key

    except HTTPException:
        raise
    except Exception as e:
        logger.error("api_key_validation_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error validating API key",
        )
