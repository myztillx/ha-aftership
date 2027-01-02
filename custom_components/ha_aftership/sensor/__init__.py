"""Sensor platform for ha_aftership."""

from typing import TYPE_CHECKING

from .packages import SENSOR_DESCRIPTIONS, AftershipPackageSensor

if TYPE_CHECKING:
    from custom_components.ha_aftership.data import AftershipConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

# Read-only coordinator-backed platform; coordinator handles serialization.
PARALLEL_UPDATES = 0

ENTITY_DESCRIPTIONS = SENSOR_DESCRIPTIONS


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AftershipConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Aftership sensor platform."""
    coordinator = entry.runtime_data.coordinator
    async_add_entities(
        AftershipPackageSensor(
            coordinator=coordinator,
            entity_description=entity_description,
        )
        for entity_description in SENSOR_DESCRIPTIONS
    )
