"""Change log endpoints."""

import math
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query

from api.auth import verify_api_key
from api.schemas.change import ChangeLogListResponse, ChangeLogResponse
from core.logging import get_logger
from database.repositories import ChangeLogRepository

logger = get_logger(__name__)

router = APIRouter(prefix="/changes", tags=["changes"])


@router.get("", response_model=ChangeLogListResponse)
async def list_changes(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    book_id: Optional[str] = Query(None, description="Filter by book ID"),
    change_type: Optional[str] = Query(None, description="Filter by change type"),
    since: Optional[datetime] = Query(None, description="Filter changes since timestamp"),
    api_key: str = Depends(verify_api_key),
):
    """
    List recent changes with filtering and pagination.

    - **page**: Page number (starts from 1)
    - **page_size**: Number of items per page (max 100)
    - **book_id**: Filter by book ID
    - **change_type**: Filter by change type (new, updated, price_change, etc.)
    - **since**: Filter changes since timestamp (ISO format)
    """
    # Calculate limit for query
    limit = page_size * page

    # Get changes
    changes = ChangeLogRepository.find_recent(
        limit=limit,
        book_id=book_id,
        change_type=change_type,
        since=since,
    )

    # Apply pagination
    skip = (page - 1) * page_size
    paginated_changes = changes[skip : skip + page_size]

    # Convert to response models
    change_responses = [
        ChangeLogResponse(
            book_id=change.book_id,
            book_name=change.book_name,
            change_type=change.change_type,
            field_changed=change.field_changed,
            old_value=change.old_value,
            new_value=change.new_value,
            timestamp=change.timestamp,
            crawl_session_id=change.crawl_session_id,
        )
        for change in paginated_changes
    ]

    total = len(changes)
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    logger.info(
        "changes_listed",
        page=page,
        page_size=page_size,
        total=total,
        filters={
            "book_id": book_id,
            "change_type": change_type,
            "since": since.isoformat() if since else None,
        },
    )

    return ChangeLogListResponse(
        changes=change_responses,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )
