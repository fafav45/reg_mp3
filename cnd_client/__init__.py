"""CND Rest API Client for Python.

A Python client library to interact with the CND Rest API (https://inscriptions-lr-1.cnd.info/api/swagger).
"""

from .client import CNDClient
from .config import CNDConfig
from .exceptions import (
    CNDAPIError,
    CNDAuthenticationError,
    CNDConnectionError,
    CNDError,
    CNDNotFoundError,
    CNDValidationError,
)
from .models import (
    APICommon,
    APIError,
    APIHeader,
    Contact,
    Dashboard,
    Entry,
    FileItem,
    FollowUpTool,
    Music,
    Param,
    School,
    Student,
    Teacher,
)

__version__ = "1.0.0"

__all__ = [
    "CNDClient",
    "CNDConfig",
    "CNDError",
    "CNDAuthenticationError",
    "CNDNotFoundError",
    "CNDValidationError",
    "CNDAPIError",
    "CNDConnectionError",
    "Dashboard",
    "Contact",
    "School",
    "Teacher",
    "Student",
    "Entry",
    "Music",
    "FileItem",
    "Param",
    "FollowUpTool",
    "APIHeader",
    "APIError",
    "APICommon",
]
