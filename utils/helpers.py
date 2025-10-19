"""Helper utility functions."""

import re
from datetime import datetime
from decimal import Decimal
from typing import Any, Optional
from urllib.parse import urljoin, urlparse


def extract_book_id_from_url(url: str) -> str:
    """
    Extract book ID from URL.

    Args:
        url: Book URL (e.g., 'catalogue/book_123/index.html')

    Returns:
        Book ID string
    """
    # Extract the book identifier from URL path
    match = re.search(r'/([^/]+)/index\.html', url)
    if match:
        return match.group(1)

    # Fallback: use last part of path
    path = urlparse(url).path
    return path.rstrip('/').split('/')[-1]


def extract_number_from_text(text: str) -> int:
    """
    Extract first number from text string.

    Args:
        text: Text containing numbers

    Returns:
        Extracted number or 0 if not found
    """
    match = re.search(r'\d+', text)
    return int(match.group()) if match else 0


def parse_price(price_str: str) -> Decimal:
    """
    Parse price string to Decimal.

    Args:
        price_str: Price string (e.g., '£51.77')

    Returns:
        Decimal price value
    """
    # Remove currency symbols and extract number
    price_clean = re.sub(r'[^\d.]', '', price_str)
    return Decimal(price_clean) if price_clean else Decimal('0.00')


def parse_availability(availability_str: str) -> tuple[str, int]:
    """
    Parse availability string to extract status and stock count.

    Args:
        availability_str: Availability text (e.g., 'In stock (22 available)')

    Returns:
        Tuple of (availability_status, stock_count)
    """
    # Extract stock count
    stock_match = re.search(r'\((\d+)\s+available\)', availability_str)
    stock_count = int(stock_match.group(1)) if stock_match else 0

    # Clean availability status
    availability = availability_str.split('(')[0].strip()

    return availability, stock_count


def normalize_url(url: str, base_url: str) -> str:
    """
    Normalize URL to absolute URL.

    Args:
        url: Relative or absolute URL
        base_url: Base URL for relative URLs

    Returns:
        Absolute URL
    """
    return urljoin(base_url, url)


def clean_text(text: Optional[str]) -> str:
    """
    Clean and normalize text.

    Args:
        text: Text to clean

    Returns:
        Cleaned text
    """
    if not text:
        return ""

    # Remove extra whitespace
    cleaned = re.sub(r'\s+', ' ', text.strip())

    return cleaned


def generate_session_id() -> str:
    """
    Generate unique session ID for crawl.

    Returns:
        Session ID string
    """
    timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
    return f"crawl_{timestamp}"


def safe_get(data: dict, *keys: str, default: Any = None) -> Any:
    """
    Safely get nested dictionary value.

    Args:
        data: Dictionary to search
        *keys: Keys to traverse
        default: Default value if key not found

    Returns:
        Value or default
    """
    for key in keys:
        if isinstance(data, dict):
            data = data.get(key, default)
        else:
            return default
    return data
