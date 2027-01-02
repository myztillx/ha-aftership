"""API package for ha_aftership."""

from .client import (
    AftershipApiClient,
    AftershipApiClientAuthenticationError,
    AftershipApiClientCommunicationError,
    AftershipApiClientError,
    AftershipApiClientRateLimitError,
)

__all__ = [
    "AftershipApiClient",
    "AftershipApiClientAuthenticationError",
    "AftershipApiClientCommunicationError",
    "AftershipApiClientError",
    "AftershipApiClientRateLimitError",
]
