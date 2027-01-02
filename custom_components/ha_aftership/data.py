"""Custom runtime data types for ha_aftership."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.loader import Integration

    from .api import AftershipApiClient
    from .coordinator import AftershipDataUpdateCoordinator


type AftershipConfigEntry = ConfigEntry[AftershipData]


@dataclass
class AftershipData:
    """Runtime data for ha_aftership config entries."""

    client: AftershipApiClient
    coordinator: AftershipDataUpdateCoordinator
    integration: Integration
