"""Configuration management for CND API Client."""

import os
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

# Automatically load .env file if available
load_dotenv()

DEFAULT_BASE_URL = "https://inscriptions-lr-1.cnd.info/api/v6"
DEFAULT_TIMEOUT = 30.0


@dataclass
class CNDConfig:
    """Configuration settings for CND REST API Client."""

    base_url: str = os.getenv("CND_BASE_URL", DEFAULT_BASE_URL)
    username: Optional[str] = os.getenv("CND_USERNAME", None)
    password: Optional[str] = os.getenv("CND_PASSWORD", None)
    token: Optional[str] = os.getenv("CND_TOKEN", None)
    timeout: float = float(os.getenv("CND_TIMEOUT", DEFAULT_TIMEOUT))
    verify_ssl: bool = os.getenv("CND_VERIFY_SSL", "true").lower() in ("true", "1", "yes")

    def __post_init__(self):
        # Normalize base URL by removing trailing slash
        if self.base_url.endswith("/"):
            self.base_url = self.base_url.rstrip("/")
