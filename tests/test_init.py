"""Tests for Aftership integration setup and lifecycle."""

from unittest.mock import AsyncMock

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.ha_aftership.api import (
    AftershipApiClientAuthenticationError,
    AftershipApiClientCommunicationError,
    AftershipApiClientError,
    AftershipApiClientRateLimitError,
)
from custom_components.ha_aftership.const import DOMAIN, SERVICE_ADD_PACKAGE, SERVICE_REMOVE_PACKAGE
from homeassistant.config_entries import SOURCE_REAUTH, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component


@pytest.mark.integration
async def test_setup_registers_services_without_entries(hass: HomeAssistant) -> None:
    """Test async_setup registers service actions before any config entry exists."""
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()

    assert hass.services.has_service(DOMAIN, SERVICE_ADD_PACKAGE)
    assert hass.services.has_service(DOMAIN, SERVICE_REMOVE_PACKAGE)


@pytest.mark.integration
async def test_setup_and_unload_entry(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
) -> None:
    """Test entry loads cleanly and unloads cleanly."""
    assert init_integration.state is ConfigEntryState.LOADED

    assert await hass.config_entries.async_unload(init_integration.entry_id)
    await hass.async_block_till_done()
    assert init_integration.state is ConfigEntryState.NOT_LOADED


@pytest.mark.integration
@pytest.mark.parametrize(
    ("error", "expected_state"),
    [
        pytest.param(
            AftershipApiClientCommunicationError("network down"),
            ConfigEntryState.SETUP_RETRY,
            id="communication-error",
        ),
        pytest.param(
            AftershipApiClientRateLimitError("rate limited", retry_after=30.0),
            ConfigEntryState.SETUP_RETRY,
            id="rate-limit-error",
        ),
        pytest.param(
            AftershipApiClientError("api error"),
            ConfigEntryState.SETUP_RETRY,
            id="generic-api-error",
        ),
        pytest.param(
            AftershipApiClientAuthenticationError("invalid key"),
            ConfigEntryState.SETUP_ERROR,
            id="auth-error",
        ),
    ],
)
async def test_setup_entry_failures(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    mock_api: AsyncMock,
    error: Exception,
    expected_state: ConfigEntryState,
) -> None:
    """Test initial refresh errors map to ConfigEntryNotReady or ConfigEntryAuthFailed."""
    mock_api.async_get_trackings.side_effect = error
    config_entry.add_to_hass(hass)

    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    assert config_entry.state is expected_state


@pytest.mark.integration
async def test_setup_auth_failure_starts_reauth_flow(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    mock_api: AsyncMock,
) -> None:
    """Test authentication error during setup triggers a reauth flow."""
    mock_api.async_get_trackings.side_effect = AftershipApiClientAuthenticationError("expired key")
    config_entry.add_to_hass(hass)

    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    assert config_entry.state is ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert len(flows) == 1
    assert flows[0]["context"]["source"] == SOURCE_REAUTH
