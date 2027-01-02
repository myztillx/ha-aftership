"""Package tracking sensors for ha_aftership."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from tracking.models import Tag, Tracking

from custom_components.ha_aftership.coordinator import AftershipDataUpdateCoordinator
from custom_components.ha_aftership.entity import AftershipEntity
from homeassistant.components.sensor import SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.const import MATCH_ALL


@dataclass(frozen=True, kw_only=True)
class AftershipSensorEntityDescription(SensorEntityDescription):
    """Describes an Aftership package sensor entity."""

    filter_fn: Callable[[Tag | None], bool]


IN_TRANSIT_TAGS: frozenset[Tag] = frozenset(
    {
        Tag.PENDING,
        Tag.IN_TRANSIT,
        Tag.OUT_FOR_DELIVERY,
    }
)

SENSOR_DESCRIPTIONS: tuple[AftershipSensorEntityDescription, ...] = (
    AftershipSensorEntityDescription(
        key="total",
        translation_key="total_packages",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        filter_fn=lambda _tag: True,
    ),
    AftershipSensorEntityDescription(
        key="in_transit",
        translation_key="in_transit_packages",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        filter_fn=lambda tag: tag in IN_TRANSIT_TAGS,
    ),
    AftershipSensorEntityDescription(
        key="delivered",
        translation_key="delivered_packages",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        filter_fn=lambda tag: tag == Tag.DELIVERED,
    ),
)


class AftershipPackageSensor(SensorEntity, AftershipEntity):
    """Sensor reporting tracked AfterShip package counts and metadata."""

    entity_description: AftershipSensorEntityDescription
    _unrecorded_attributes = frozenset({MATCH_ALL})

    def __init__(
        self,
        coordinator: AftershipDataUpdateCoordinator,
        entity_description: AftershipSensorEntityDescription,
    ) -> None:
        """Initialize the package sensor."""
        super().__init__(coordinator, entity_description)

    @property
    def native_value(self) -> int:
        """Return the count of matching packages."""
        return len(self._get_filtered_trackings())

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return detailed tracking metadata for matching packages."""
        filtered_trackings = self._get_filtered_trackings()
        trackings_attrs: list[dict[str, Any]] = []

        for item in filtered_trackings:
            checkpoints = [
                {
                    "checkpoint_time": checkpoint.checkpoint_time,
                    "location": checkpoint.location,
                    "city": checkpoint.city,
                    "state": checkpoint.state,
                    "postal_code": checkpoint.postal_code,
                    "country": checkpoint.country_region,
                    "message": checkpoint.message,
                    "tag": checkpoint.tag.value if checkpoint.tag else None,
                }
                for checkpoint in (item.checkpoints or [])
            ]
            tracking_info: dict[str, Any] = {
                "tracking_number": item.tracking_number,
                "slug": item.slug,
                "tag": item.tag.value if item.tag else None,
                "subtag": item.subtag,
                "title": item.title,
                "created_at": item.created_at,
                "updated_at": item.updated_at,
                "expected_delivery": (
                    item.courier_estimated_delivery_date.estimated_delivery_date
                    if item.courier_estimated_delivery_date
                    else None
                ),
                "checkpoints": checkpoints,
            }
            trackings_attrs.append(tracking_info)

        return {"trackings": trackings_attrs}

    def _get_filtered_trackings(self) -> list[Tracking]:
        """Return trackings from coordinator data matching this sensor's filter."""
        if not self.coordinator.data or not self.coordinator.data.data or not self.coordinator.data.data.trackings:
            return []

        return [item for item in self.coordinator.data.data.trackings if self.entity_description.filter_fn(item.tag)]
