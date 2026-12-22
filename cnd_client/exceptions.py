"""Custom exceptions for CND API Client."""

from typing import Any, Optional


class CNDError(Exception):
    """Base exception for all CND client errors."""

    def __init__(self, message: str, status_code: Optional[int] = None, response_data: Any = None):
        super().__init__(message)
        self.status_code = status_code
        self.response_data = response_data


class CNDAuthenticationError(CNDError):
    """Raised when authentication fails (HTTP 401/403 or invalid credentials)."""
    pass


class CNDNotFoundError(CNDError):
    """Raised when a requested resource is not found (HTTP 404)."""
    pass


class CNDValidationError(CNDError):
    """Raised when API parameters or payload validation fails."""
    pass


class CNDAPIError(CNDError):
    """Raised when the CND API returns an error response."""
    pass


class CNDConnectionError(CNDError):
    """Raised when network communication with the CND API fails."""
    pass
