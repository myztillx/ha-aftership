"""Tests for Aftership package tracking sensors."""

from unittest.mock import AsyncMock

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed
from tracking.models import GetTrackingsResponse, GetTrackingsResponseData

from custom_components.ha_aftership.api import (
    AftershipApiClientAuthenticationError,
    AftershipApiClientCommunicationError,
)
from custom_components.ha_aftership.const import DOMAIN, UPDATE_INTERVAL
from homeassistant.config_entries import SOURCE_REAUTH
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er


@pytest.mark.integration
async def test_sensor_states_and_attributes(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    entity_registry: er.EntityRegistry,
    device_registry: dr.DeviceRegistry,
) -> None:
    """Test sensor states, tracking attributes, entity registry, and device info."""
    total_state = hass.states.get("sensor.aftership_total_packages")
    assert total_state is not None
    assert total_state.state == "4"
    assert len(total_state.attributes["trackings"]) == 4

    in_transit_state = hass.states.get("sensor.aftership_in_transit_packages")
    assert in_transit_state is not None
    assert in_transit_state.state == "2"
    in_transit_trackings = in_transit_state.attributes["trackings"]
    assert len(in_transit_trackings) == 2
    assert in_transit_trackings[0]["tracking_number"] == "1Z999AA10123456784"
    assert in_transit_trackings[0]["expected_delivery"] == "2027-01-03"
    assert in_transit_trackings[0]["checkpoints"][0]["postal_code"] == "94105"

    delivered_state = hass.states.get("sensor.aftership_delivered_packages")
    assert delivered_state is not None
    assert delivered_state.state == "1"
    assert delivered_state.attributes["trackings"][0]["tracking_number"] == "771234567890"

    total_entry = entity_registry.async_get("sensor.aftership_total_packages")
    assert total_entry is not None
    assert total_entry.unique_id == f"{init_integration.entry_id}_total"

    in_transit_entry = entity_registry.async_get("sensor.aftership_in_transit_packages")
    assert in_transit_entry is not None
    assert in_transit_entry.unique_id == f"{init_integration.entry_id}_in_transit"

    delivered_entry = entity_registry.async_get("sensor.aftership_delivered_packages")
    assert delivered_entry is not None
    assert delivered_entry.unique_id == f"{init_integration.entry_id}_delivered"

    device = device_registry.async_get_device_by_identifier(
        (DOMAIN, init_integration.entry_id),
        init_integration.entry_id,
    )
    assert device is not None
    assert device.name == "Aftership"
    assert device.manufacturer == "AfterShip"
    assert device.model == "Tracking"
    assert device.entry_type is dr.DeviceEntryType.SERVICE


@pytest.mark.integration
async def test_sensor_empty_trackings(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    mock_api: AsyncMock,
) -> None:
    """Test sensors report 0 and empty lists when AfterShip returns no trackings."""
    mock_api.async_get_trackings.return_value = GetTrackingsResponse(
        data=GetTrackingsResponseData(trackings=[]),
    )
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    for entity_id in (
        "sensor.aftership_total_packages",
        "sensor.aftership_in_transit_packages",
        "sensor.aftership_delivered_packages",
    ):
        state = hass.states.get(entity_id)
        assert state is not None
        assert state.state == "0"
        assert state.attributes["trackings"] == []


@pytest.mark.integration
@pytest.mark.usefixtures("init_integration")
async def test_sensor_unavailable_on_update_failure_and_recovers(
    hass: HomeAssistant,
    mock_api: AsyncMock,
    sample_trackings_response: GetTrackingsResponse,
    freezer: FrozenDateTimeFactory,
) -> None:
    """Test sensors become unavailable on coordinator error and recover on next poll."""
    mock_api.async_get_trackings.side_effect = AftershipApiClientCommunicationError("API down")
    freezer.tick(UPDATE_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    state = hass.states.get("sensor.aftership_total_packages")
    assert state is not None
    assert state.state == STATE_UNAVAILABLE

    mock_api.async_get_trackings.side_effect = None
    mock_api.async_get_trackings.return_value = sample_trackings_response
    freezer.tick(UPDATE_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    state = hass.states.get("sensor.aftership_total_packages")
    assert state is not None
    assert state.state == "4"


@pytest.mark.integration
@pytest.mark.usefixtures("init_integration")
async def test_coordinator_auth_error_triggers_reauth(
    hass: HomeAssistant,
    mock_api: AsyncMock,
    freezer: FrozenDateTimeFactory,
) -> None:
    """Test auth error during scheduled poll marks entities unavailable and starts reauth."""
    mock_api.async_get_trackings.side_effect = AftershipApiClientAuthenticationError("revoked")
    freezer.tick(UPDATE_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    state = hass.states.get("sensor.aftership_total_packages")
    assert state is not None
    assert state.state == STATE_UNAVAILABLE

    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert len(flows) == 1
    assert flows[0]["context"]["source"] == SOURCE_REAUTH
