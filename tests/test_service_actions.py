"""Tests for Aftership service actions."""

from unittest.mock import AsyncMock, patch

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from tracking.models import GetTrackingsResponse, GetTrackingsResponseData

from custom_components.ha_aftership.api import AftershipApiClientAuthenticationError, AftershipApiClientError
from custom_components.ha_aftership.const import (
    ATTR_COURIER,
    ATTR_TITLE,
    ATTR_TRACKING_NUMBER,
    DOMAIN,
    SERVICE_ADD_PACKAGE,
    SERVICE_REMOVE_PACKAGE,
)
from homeassistant.config_entries import SOURCE_REAUTH
from homeassistant.const import ATTR_CONFIG_ENTRY_ID
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError


@pytest.mark.integration
async def test_add_package_success(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_api: AsyncMock,
) -> None:
    """Test add_package calls the API and schedules a coordinator refresh."""
    with patch("custom_components.ha_aftership.service_actions.add_package_service.REFRESH_DELAY_SECONDS", 0):
        await hass.services.async_call(
            DOMAIN,
            SERVICE_ADD_PACKAGE,
            {
                ATTR_CONFIG_ENTRY_ID: init_integration.entry_id,
                ATTR_TRACKING_NUMBER: "1ZNEWTRACKING001",
                ATTR_TITLE: "New shoes",
                ATTR_COURIER: "ups",
            },
            blocking=True,
        )
        await hass.async_block_till_done()

    mock_api.async_add_tracking.assert_awaited_once_with("1ZNEWTRACKING001", "New shoes", "ups")
    assert mock_api.async_get_trackings.await_count == 2


@pytest.mark.integration
async def test_add_package_auth_error_triggers_reauth(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_api: AsyncMock,
) -> None:
    """Test add_package starts reauth and raises HomeAssistantError on auth failure."""
    mock_api.async_add_tracking.side_effect = AftershipApiClientAuthenticationError("revoked")

    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            DOMAIN,
            SERVICE_ADD_PACKAGE,
            {
                ATTR_CONFIG_ENTRY_ID: init_integration.entry_id,
                ATTR_TRACKING_NUMBER: "1ZNEWTRACKING001",
            },
            blocking=True,
        )

    await hass.async_block_till_done()
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert len(flows) == 1
    assert flows[0]["context"]["source"] == SOURCE_REAUTH


@pytest.mark.integration
async def test_add_package_api_error_raises(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_api: AsyncMock,
) -> None:
    """Test add_package raises HomeAssistantError on API error."""
    mock_api.async_add_tracking.side_effect = AftershipApiClientError("already exists")

    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            DOMAIN,
            SERVICE_ADD_PACKAGE,
            {
                ATTR_CONFIG_ENTRY_ID: init_integration.entry_id,
                ATTR_TRACKING_NUMBER: "1ZNEWTRACKING001",
            },
            blocking=True,
        )


@pytest.mark.integration
@pytest.mark.usefixtures("init_integration")
async def test_add_package_invalid_config_entry_raises(hass: HomeAssistant) -> None:
    """Test add_package raises ServiceValidationError for unknown config_entry_id."""
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN,
            SERVICE_ADD_PACKAGE,
            {
                ATTR_CONFIG_ENTRY_ID: "nonexistent_entry_id",
                ATTR_TRACKING_NUMBER: "1ZNEWTRACKING001",
            },
            blocking=True,
        )


@pytest.mark.integration
async def test_remove_package_success(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_api: AsyncMock,
) -> None:
    """Test remove_package resolves tracking ID and removes it via the API."""
    with patch("custom_components.ha_aftership.service_actions.remove_package_service.REFRESH_DELAY_SECONDS", 0):
        await hass.services.async_call(
            DOMAIN,
            SERVICE_REMOVE_PACKAGE,
            {
                ATTR_CONFIG_ENTRY_ID: init_integration.entry_id,
                ATTR_TRACKING_NUMBER: "1Z999AA10123456784",
            },
            blocking=True,
        )
        await hass.async_block_till_done()

    mock_api.async_remove_tracking_by_id.assert_awaited_once_with("trk_in_transit")
    assert mock_api.async_get_trackings.await_count == 2


@pytest.mark.integration
async def test_remove_package_not_found_raises(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
) -> None:
    """Test remove_package raises ServiceValidationError when tracking number is absent."""
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN,
            SERVICE_REMOVE_PACKAGE,
            {
                ATTR_CONFIG_ENTRY_ID: init_integration.entry_id,
                ATTR_TRACKING_NUMBER: "DOES_NOT_EXIST",
            },
            blocking=True,
        )


@pytest.mark.integration
async def test_remove_package_no_data_raises(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    mock_api: AsyncMock,
) -> None:
    """Test remove_package raises ServiceValidationError when no trackings exist."""
    mock_api.async_get_trackings.return_value = GetTrackingsResponse(
        data=GetTrackingsResponseData(trackings=[]),
    )
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN,
            SERVICE_REMOVE_PACKAGE,
            {
                ATTR_CONFIG_ENTRY_ID: config_entry.entry_id,
                ATTR_TRACKING_NUMBER: "1Z999AA10123456784",
            },
            blocking=True,
        )


@pytest.mark.integration
async def test_remove_package_auth_error_triggers_reauth(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_api: AsyncMock,
) -> None:
    """Test remove_package starts reauth and raises HomeAssistantError on auth failure."""
    mock_api.async_remove_tracking_by_id.side_effect = AftershipApiClientAuthenticationError("revoked")

    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            DOMAIN,
            SERVICE_REMOVE_PACKAGE,
            {
                ATTR_CONFIG_ENTRY_ID: init_integration.entry_id,
                ATTR_TRACKING_NUMBER: "1Z999AA10123456784",
            },
            blocking=True,
        )

    await hass.async_block_till_done()
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert len(flows) == 1
    assert flows[0]["context"]["source"] == SOURCE_REAUTH


@pytest.mark.integration
async def test_remove_package_api_error_raises(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_api: AsyncMock,
) -> None:
    """Test remove_package raises HomeAssistantError on API error."""
    mock_api.async_remove_tracking_by_id.side_effect = AftershipApiClientError("delete failed")

    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            DOMAIN,
            SERVICE_REMOVE_PACKAGE,
            {
                ATTR_CONFIG_ENTRY_ID: init_integration.entry_id,
                ATTR_TRACKING_NUMBER: "1Z999AA10123456784",
            },
            blocking=True,
        )
