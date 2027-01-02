"""Tests for Aftership diagnostics."""

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.components.diagnostics import get_diagnostics_for_config_entry
from pytest_homeassistant_custom_component.typing import ClientSessionGenerator

from homeassistant.components.diagnostics import REDACTED
from homeassistant.const import CONF_API_KEY
from homeassistant.core import HomeAssistant


@pytest.mark.integration
async def test_diagnostics_redaction_and_summary(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    init_integration: MockConfigEntry,
    api_key: str,
    api_key_unique_id: str,
) -> None:
    """Test diagnostics output summarizes tracking counts and redacts secrets."""
    diagnostics = await get_diagnostics_for_config_entry(hass, hass_client, init_integration)

    assert diagnostics["entry"]["data"][CONF_API_KEY] == REDACTED
    assert diagnostics["entry"]["unique_id"] == REDACTED
    assert api_key not in str(diagnostics)
    assert api_key_unique_id not in str(diagnostics)

    assert diagnostics["coordinator"]["last_update_success"] is True
    assert diagnostics["coordinator"]["tracking_count"] == 4
    assert diagnostics["coordinator"]["tag_counts"] == {
        "InTransit": 1,
        "OutForDelivery": 1,
        "Delivered": 1,
        "Exception": 1,
    }
    assert len(diagnostics["devices"]) == 1
    assert diagnostics["devices"][0]["entity_count"] == 3
