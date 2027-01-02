"""Unit tests for AftershipApiClient exception mapping and SDK delegation."""

from unittest.mock import MagicMock, patch

import httpx
import pytest
from tracking.exceptions import (
    ApiException,
    BadRequestError,
    ForbiddenError,
    InternalError,
    InvalidApiKeyError,
    RateLimitExceedError,
    TimedOutError,
    TooManyRequestsError,
    UnauthorizedError,
)
from tracking.models import GetTrackingsResponse

from custom_components.ha_aftership.api import (
    AftershipApiClient,
    AftershipApiClientAuthenticationError,
    AftershipApiClientCommunicationError,
    AftershipApiClientError,
    AftershipApiClientRateLimitError,
)
from homeassistant.core import HomeAssistant


@pytest.mark.unit
def test_client_empty_api_key_raises_auth_error(hass: HomeAssistant) -> None:
    """Test initializing client with an empty API key raises authentication error."""
    with pytest.raises(AftershipApiClientAuthenticationError):
        AftershipApiClient(hass, "")


@pytest.mark.unit
async def test_client_methods_delegate_to_sdk(
    hass: HomeAssistant,
    api_key: str,
    sample_trackings_response: GetTrackingsResponse,
) -> None:
    """Test async methods call the underlying AfterShip SDK methods."""
    with patch("custom_components.ha_aftership.api.client.tracking.Client") as sdk_cls:
        sdk = sdk_cls.return_value
        sdk.tracking.get_trackings.return_value = sample_trackings_response

        client = AftershipApiClient(hass, api_key)

        assert await client.async_get_trackings() is sample_trackings_response
        await client.async_test_connection()
        sdk.courier.get_couriers.assert_called_once_with()

        await client.async_add_tracking("1Z123", title="Book", courier="ups")
        sdk.tracking.create_tracking.assert_called_once()
        req = sdk.tracking.create_tracking.call_args.args[0]
        assert req.tracking_number == "1Z123"
        assert req.title == "Book"
        assert req.slug == "ups"

        await client.async_remove_tracking_by_id("trk_1")
        sdk.tracking.delete_tracking_by_id.assert_called_once_with("trk_1")


@pytest.mark.unit
@pytest.mark.parametrize(
    ("sdk_error", "expected_error"),
    [
        pytest.param(
            UnauthorizedError(code="401", message="unauthorized", status_code=401),
            AftershipApiClientAuthenticationError,
            id="unauthorized",
        ),
        pytest.param(
            ForbiddenError(code="403", message="forbidden", status_code=403),
            AftershipApiClientAuthenticationError,
            id="forbidden",
        ),
        pytest.param(
            InvalidApiKeyError(code="401", message="invalid key", status_code=401),
            AftershipApiClientAuthenticationError,
            id="invalid-key",
        ),
        pytest.param(
            ApiException(code="401", message="generic 401", status_code=401),
            AftershipApiClientAuthenticationError,
            id="api-exception-401",
        ),
        pytest.param(
            TooManyRequestsError(
                code="429",
                message="too many",
                status_code=429,
                response_header={"Retry-After": ["45"]},
            ),
            AftershipApiClientRateLimitError,
            id="too-many-requests",
        ),
        pytest.param(
            RateLimitExceedError(code="429", message="rate limit", status_code=429),
            AftershipApiClientRateLimitError,
            id="rate-limit-exceed",
        ),
        pytest.param(
            ApiException(code="429", message="generic 429", status_code=429),
            AftershipApiClientRateLimitError,
            id="api-exception-429",
        ),
        pytest.param(
            TimedOutError(code="timed_out", message="timeout"),
            AftershipApiClientCommunicationError,
            id="timed-out",
        ),
        pytest.param(
            InternalError(code="500", message="server error", status_code=500),
            AftershipApiClientCommunicationError,
            id="internal-error",
        ),
        pytest.param(
            ApiException(code="502", message="bad gateway", status_code=502),
            AftershipApiClientCommunicationError,
            id="api-exception-502",
        ),
        pytest.param(
            httpx.ConnectError("connection refused"),
            AftershipApiClientCommunicationError,
            id="httpx-connect-error",
        ),
        pytest.param(
            BadRequestError(code="400", message="bad request", status_code=400),
            AftershipApiClientError,
            id="bad-request",
        ),
    ],
)
async def test_client_exception_mapping(
    hass: HomeAssistant,
    api_key: str,
    sdk_error: Exception,
    expected_error: type[Exception],
) -> None:
    """Test SDK and transport exceptions map to the expected client exception."""
    with patch("custom_components.ha_aftership.api.client.tracking.Client") as sdk_cls:
        sdk_cls.return_value.courier.get_couriers = MagicMock(side_effect=sdk_error)
        client = AftershipApiClient(hass, api_key)

        with pytest.raises(expected_error):
            await client.async_test_connection()


@pytest.mark.unit
async def test_client_rate_limit_parses_retry_after(
    hass: HomeAssistant,
    api_key: str,
) -> None:
    """Test Retry-After header is parsed onto AftershipApiClientRateLimitError."""
    sdk_error = TooManyRequestsError(
        code="429",
        message="too many",
        status_code=429,
        response_header={"Retry-After": ["30"]},
    )
    with patch("custom_components.ha_aftership.api.client.tracking.Client") as sdk_cls:
        sdk_cls.return_value.tracking.get_trackings = MagicMock(side_effect=sdk_error)
        client = AftershipApiClient(hass, api_key)

        with pytest.raises(AftershipApiClientRateLimitError) as exc_info:
            await client.async_get_trackings()

    assert exc_info.value.retry_after == 30.0
