"""Custom exceptions for API."""

from fastapi import HTTPException, status


class BookNotFoundError(HTTPException):
    """Book not found exception."""

    def __init__(self, book_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with ID '{book_id}' not found",
        )


class InvalidParametersError(HTTPException):
    """Invalid parameters exception."""

    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )


class RateLimitExceededError(HTTPException):
    """Rate limit exceeded exception."""

    def __init__(self):
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please try again later.",
        )
