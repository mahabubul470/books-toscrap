"""Content hashing utilities for change detection."""

import hashlib
from typing import Any, Dict


def generate_content_hash(data: Dict[str, Any], fields: list[str] = None) -> str:
    """
    Generate SHA256 hash from dictionary data.

    Args:
        data: Dictionary containing data to hash
        fields: List of fields to include in hash (if None, uses all fields)

    Returns:
        SHA256 hex digest string
    """
    if fields:
        # Only hash specified fields
        hash_data = {k: data.get(k) for k in fields if k in data}
    else:
        hash_data = data

    # Sort keys for consistent hashing
    sorted_data = str(sorted(hash_data.items()))

    # Generate SHA256 hash
    return hashlib.sha256(sorted_data.encode()).hexdigest()


def generate_book_hash(book_data: Dict[str, Any]) -> str:
    """
    Generate hash for book data based on key fields.

    Args:
        book_data: Book data dictionary

    Returns:
        SHA256 hash of book content
    """
    # Fields that matter for change detection
    key_fields = [
        "name",
        "price_incl_tax",
        "price_excl_tax",
        "availability",
        "stock_count",
        "rating",
        "description",
    ]

    return generate_content_hash(book_data, key_fields)


def compare_hashes(old_hash: str, new_hash: str) -> bool:
    """
    Compare two hashes to detect changes.

    Args:
        old_hash: Previous content hash
        new_hash: Current content hash

    Returns:
        True if hashes differ (content changed), False otherwise
    """
    return old_hash != new_hash
