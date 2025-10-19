"""ChangeLog Pydantic schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ChangeLogResponse(BaseModel):
    """Change log response schema."""

    book_id: str
    book_name: Optional[str] = None
    change_type: str
    field_changed: Optional[str] = None
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    timestamp: datetime
    crawl_session_id: Optional[str] = None

    class Config:
        from_attributes = True


class ChangeLogListResponse(BaseModel):
    """Paginated change log list response."""

    changes: list[ChangeLogResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class ChangeLogFilterParams(BaseModel):
    """Change log filter parameters."""

    book_id: Optional[str] = Field(None, description="Filter by book ID")
    change_type: Optional[str] = Field(None, description="Filter by change type")
    since: Optional[datetime] = Field(None, description="Filter changes since timestamp")
