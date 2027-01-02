"""The Aftership integration."""

from typing import TYPE_CHECKING

from homeassistant.const import CONF_API_KEY, Platform
import homeassistant.helpers.config_validation as cv
from homeassistant.loader import async_get_loaded_integration

from .api import AftershipApiClient
from .const import DOMAIN
from .coordinator import AftershipDataUpdateCoordinator
from .data import AftershipData
from .service_actions import async_setup_services

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.typing import ConfigType

    from .data import AftershipConfigEntry

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the Aftership integration and register its service actions."""
    async_setup_services(hass)
    return True


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AftershipConfigEntry,
) -> bool:
    """Set up Aftership from a config entry."""
    client = AftershipApiClient(hass, entry.data[CONF_API_KEY])
    coordinator = AftershipDataUpdateCoordinator(hass=hass, config_entry=entry)

    entry.runtime_data = AftershipData(
        client=client,
        integration=async_get_loaded_integration(hass, entry.domain),
        coordinator=coordinator,
    )

    await coordinator.async_config_entry_first_refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: AftershipConfigEntry,
) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
