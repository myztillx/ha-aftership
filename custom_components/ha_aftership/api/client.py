"""API client wrapper for the AfterShip Tracking SDK."""

from collections.abc import Callable

import httpx
import tracking
from tracking import GetTrackingsResponse, auth
from tracking.exceptions import (
    ApiException,
    ForbiddenError,
    InternalError,
    InvalidApiKeyError,
    RateLimitExceedError,
    TimedOutError,
    TooManyRequestsError,
    UnauthorizedError,
)

from homeassistant.core import HomeAssistant

DEFAULT_TIMEOUT_MS = 10000


class AftershipApiClientError(Exception):
    """Base exception for AfterShip API errors."""


class AftershipApiClientCommunicationError(AftershipApiClientError):
    """Exception for network, timeout, or server communication errors."""


class AftershipApiClientRateLimitError(AftershipApiClientCommunicationError):
    """Exception for AfterShip API rate limit responses."""

    def __init__(self, message: str, retry_after: float | None = None) -> None:
        """Initialize the rate limit error."""
        super().__init__(message)
        self.retry_after = retry_after


class AftershipApiClientAuthenticationError(AftershipApiClientError):
    """Exception for invalid or rejected AfterShip API credentials."""


def _parse_retry_after(exception: ApiException) -> float | None:
    """Extract Retry-After seconds from an SDK response header if present."""
    headers = exception.response_header
    if not isinstance(headers, dict):
        return None
    for key, value in headers.items():
        if key.lower() == "retry-after":
            raw = value[0] if isinstance(value, list) and value else value
            if not isinstance(raw, (str, int, float)):
                return None
            try:
                return float(raw)
            except ValueError:
                return None
    return None


class AftershipApiClient:
    """Async wrapper around the AfterShip Tracking Python SDK."""

    def __init__(
        self,
        hass: HomeAssistant,
        api_key: str,
    ) -> None:
        """Initialize the AfterShip API client."""
        self.hass = hass
        self._api_key = api_key
        try:
            config = tracking.Configuration(
                api_key=api_key,
                authentication_type=auth.ApiKey,
                max_retry=0,
                timeout=DEFAULT_TIMEOUT_MS,
            )
        except InvalidApiKeyError as err:
            msg = "Invalid AfterShip API key"
            raise AftershipApiClientAuthenticationError(msg) from err
        self._client = tracking.Client(config)

    async def _async_call[_T, *Ts](
        self,
        func: Callable[[*Ts], _T],
        *args: *Ts,
    ) -> _T:
        """Run a synchronous SDK call in the executor and map SDK exceptions."""
        try:
            return await self.hass.async_add_executor_job(func, *args)
        except (InvalidApiKeyError, UnauthorizedError, ForbiddenError) as err:
            msg = f"Authentication failed: {err.message}"
            raise AftershipApiClientAuthenticationError(msg) from err
        except (RateLimitExceedError, TooManyRequestsError) as err:
            msg = f"Rate limit exceeded: {err.message}"
            raise AftershipApiClientRateLimitError(msg, retry_after=_parse_retry_after(err)) from err
        except (TimedOutError, InternalError) as err:
            msg = f"Communication error with AfterShip API: {err.message}"
            raise AftershipApiClientCommunicationError(msg) from err
        except (httpx.HTTPError, OSError) as err:
            msg = f"Connection error communicating with AfterShip API: {err}"
            raise AftershipApiClientCommunicationError(msg) from err
        except ApiException as err:
            if err.status_code in (401, 403):
                msg = f"Authentication failed: {err.message}"
                raise AftershipApiClientAuthenticationError(msg) from err
            if err.status_code == 429:
                msg = f"Rate limit exceeded: {err.message}"
                raise AftershipApiClientRateLimitError(msg, retry_after=_parse_retry_after(err)) from err
            if err.status_code is not None and err.status_code >= 500:
                msg = f"AfterShip server error ({err.status_code}): {err.message}"
                raise AftershipApiClientCommunicationError(msg) from err
            msg = f"AfterShip API error: {err.message}"
            raise AftershipApiClientError(msg) from err

    async def async_get_trackings(self) -> GetTrackingsResponse:
        """Fetch all trackings from the AfterShip API."""
        return await self._async_call(self._client.tracking.get_trackings)

    async def async_add_tracking(
        self,
        tracking_number: str,
        title: str | None = None,
        courier: str | None = None,
    ) -> None:
        """Create a new tracking in AfterShip."""
        req = tracking.CreateTrackingRequest()
        req.tracking_number = tracking_number
        if title:
            req.title = title
        if courier:
            req.slug = courier
        await self._async_call(self._client.tracking.create_tracking, req)

    async def async_remove_tracking_by_id(self, tracking_id: str) -> None:
        """Delete a tracking from AfterShip by its tracking ID."""
        await self._async_call(self._client.tracking.delete_tracking_by_id, tracking_id)

    async def async_test_connection(self) -> None:
        """Verify the API key and connectivity against the AfterShip API."""
        await self._async_call(self._client.courier.get_couriers)
