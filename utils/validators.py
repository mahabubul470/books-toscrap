"""Custom Pydantic validators."""

from decimal import Decimal
from typing import Any

from pydantic import field_validator


def validate_positive_decimal(value: Any) -> Decimal:
    """
    Validate that decimal value is positive.

    Args:
        value: Value to validate

    Returns:
        Validated Decimal value

    Raises:
        ValueError: If value is negative
    """
    if isinstance(value, (int, float)):
        value = Decimal(str(value))
    elif not isinstance(value, Decimal):
        value = Decimal(value)

    if value < 0:
        raise ValueError("Value must be positive")

    return value


def validate_rating(value: int) -> int:
    """
    Validate book rating (0-5).

    Args:
        value: Rating value

    Returns:
        Validated rating

    Raises:
        ValueError: If rating not in valid range
    """
    if not 0 <= value <= 5:
        raise ValueError("Rating must be between 0 and 5")

    return value


def validate_non_empty_string(value: str) -> str:
    """
    Validate that string is not empty.

    Args:
        value: String to validate

    Returns:
        Validated string

    Raises:
        ValueError: If string is empty
    """
    if not value or not value.strip():
        raise ValueError("String cannot be empty")

    return value.strip()
