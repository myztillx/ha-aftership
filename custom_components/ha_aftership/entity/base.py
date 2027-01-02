"""Base entity class for ha_aftership."""

from typing import TYPE_CHECKING

from custom_components.ha_aftership.const import ATTRIBUTION
from custom_components.ha_aftership.coordinator import AftershipDataUpdateCoordinator
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

if TYPE_CHECKING:
    from homeassistant.helpers.entity import EntityDescription


class AftershipEntity(CoordinatorEntity[AftershipDataUpdateCoordinator]):
    """Base entity for all Aftership entities."""

    _attr_attribution = ATTRIBUTION
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: AftershipDataUpdateCoordinator,
        entity_description: EntityDescription,
    ) -> None:
        """Initialize the base entity."""
        super().__init__(coordinator)
        self.entity_description = entity_description
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_{entity_description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={
                (
                    coordinator.config_entry.domain,
                    coordinator.config_entry.entry_id,
                ),
            },
            name=coordinator.config_entry.title,
            manufacturer="AfterShip",
            model="Tracking",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://admin.aftership.com/",
        )
