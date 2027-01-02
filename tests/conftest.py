"""Shared pytest fixtures for ha_aftership tests."""

from collections.abc import Generator
import hashlib
import logging
from unittest.mock import AsyncMock, patch

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from tracking.models import (
    Checkpoint,
    GetTrackingsResponse,
    GetTrackingsResponseData,
    Tag,
    Tracking,
    TrackingCourierEstimatedDeliveryDate,
)

from custom_components.ha_aftership.const import DEFAULT_NAME, DOMAIN
from homeassistant.const import CONF_API_KEY
from homeassistant.core import HomeAssistant

TEST_API_KEY = "asat_test_api_key_1234567890"
TEST_UNIQUE_ID = hashlib.sha256(TEST_API_KEY.encode()).hexdigest()


def build_sample_trackings_response() -> GetTrackingsResponse:
    """Build a sample GetTrackingsResponse covering all sensor filters."""
    in_transit = Tracking(
        id="trk_in_transit",
        tracking_number="1Z999AA10123456784",
        slug="ups",
        tag=Tag.IN_TRANSIT,
        subtag="InTransit_001",
        title="Headphones",
        created_at="2026-12-30T08:00:00+00:00",
        updated_at="2027-01-01T10:00:00+00:00",
        courier_estimated_delivery_date=TrackingCourierEstimatedDeliveryDate(
            estimated_delivery_date="2027-01-03",
        ),
        checkpoints=[
            Checkpoint(
                checkpoint_time="2027-01-01T10:00:00+00:00",
                location="San Francisco, CA",
                city="San Francisco",
                state="CA",
                postal_code="94105",
                country_region="USA",
                message="Arrived at facility",
                tag=Tag.IN_TRANSIT,
            ),
        ],
    )
    out_for_delivery = Tracking(
        id="trk_ofd",
        tracking_number="9400111899223344556677",
        slug="usps",
        tag=Tag.OUT_FOR_DELIVERY,
        subtag="OutForDelivery_001",
        title="Keyboard",
        created_at="2026-12-29T12:00:00+00:00",
        updated_at="2027-01-01T07:00:00+00:00",
        checkpoints=[],
    )
    delivered = Tracking(
        id="trk_delivered",
        tracking_number="771234567890",
        slug="fedex",
        tag=Tag.DELIVERED,
        subtag="Delivered_001",
        title="Monitor stand",
        created_at="2026-12-20T08:00:00+00:00",
        updated_at="2026-12-24T15:30:00+00:00",
        checkpoints=[],
    )
    exception_pkg = Tracking(
        id="trk_exception",
        tracking_number="DHL000011112222",
        slug="dhl",
        tag=Tag.EXCEPTION,
        subtag="Exception_001",
        title="Cable",
        created_at="2026-12-28T08:00:00+00:00",
        updated_at="2026-12-31T15:30:00+00:00",
        checkpoints=[],
    )
    return GetTrackingsResponse(
        data=GetTrackingsResponseData(
            trackings=[in_transit, out_for_delivery, delivered, exception_pkg],
        )
    )


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Enable loading custom integrations in all tests."""


@pytest.fixture(autouse=True)
def fail_on_deprecation_report(caplog: pytest.LogCaptureFixture) -> Generator[None]:
    """Fail any test that logs a Home Assistant deprecation report for ha_aftership."""
    yield
    for record in caplog.records:
        if record.levelno < logging.WARNING:
            continue
        message = record.getMessage()
        if f"Detected that custom integration '{DOMAIN}'" in message or f"was used from {DOMAIN}" in message:
            pytest.fail(f"Home Assistant deprecation reported: {message}")


@pytest.fixture
def api_key() -> str:
    """Return the test AfterShip API key."""
    return TEST_API_KEY


@pytest.fixture
def api_key_unique_id() -> str:
    """Return the expected hashed unique ID for the test API key."""
    return TEST_UNIQUE_ID


@pytest.fixture
def sample_trackings_response() -> GetTrackingsResponse:
    """Return a fresh sample GetTrackingsResponse covering all sensor filters."""
    return build_sample_trackings_response()


@pytest.fixture
def config_entry() -> MockConfigEntry:
    """Create a mock Aftership config entry."""
    return MockConfigEntry(
        domain=DOMAIN,
        title=DEFAULT_NAME,
        data={CONF_API_KEY: TEST_API_KEY},
        unique_id=TEST_UNIQUE_ID,
        version=1,
    )


@pytest.fixture
def mock_api() -> Generator[AsyncMock]:
    """Patch AftershipApiClient at all integration import sites."""
    with (
        patch("custom_components.ha_aftership.AftershipApiClient", autospec=True) as client_class,
        patch(
            "custom_components.ha_aftership.config_flow_handler.validators.credentials.AftershipApiClient",
            new=client_class,
        ),
    ):
        client = client_class.return_value
        client.async_get_trackings.return_value = build_sample_trackings_response()
        client.async_test_connection.return_value = None
        client.async_add_tracking.return_value = None
        client.async_remove_tracking_by_id.return_value = None
        yield client


@pytest.fixture
async def init_integration(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    mock_api: AsyncMock,
) -> MockConfigEntry:
    """Set up the Aftership integration with mocked API responses."""
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    return config_entry
