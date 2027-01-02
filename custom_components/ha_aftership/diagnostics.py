"""Diagnostics support for ha_aftership."""

from typing import TYPE_CHECKING, Any

from homeassistant.const import CONF_API_KEY
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.redact import async_redact_data

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .data import AftershipConfigEntry

TO_REDACT = {
    CONF_API_KEY,
    "api_key",
    "token",
    "unique_id",
    "tracking_number",
    "order_id",
    "order_number",
    "customer_name",
    "emails",
    "smses",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant,
    entry: AftershipConfigEntry,
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator = entry.runtime_data.coordinator
    integration = entry.runtime_data.integration

    device_reg = dr.async_get(hass)
    entity_reg = er.async_get(hass)

    devices = dr.async_entries_for_config_entry(device_reg, entry.entry_id)
    device_info = []
    for device in devices:
        entities = er.async_entries_for_device(entity_reg, device.id)
        device_info.append(
            {
                "id": device.id,
                "name": device.name,
                "manufacturer": device.manufacturer,
                "model": device.model,
                "sw_version": device.sw_version,
                "entity_count": len(entities),
                "entities": [
                    {
                        "entity_id": entity.entity_id,
                        "platform": entity.platform,
                        "original_name": entity.original_name,
                        "disabled": entity.disabled,
                        "disabled_by": entity.disabled_by.value if entity.disabled_by else None,
                    }
                    for entity in entities
                ],
            }
        )

    trackings = (
        coordinator.data.data.trackings
        if coordinator.data and coordinator.data.data and coordinator.data.data.trackings
        else []
    )
    tag_counts: dict[str, int] = {}
    for item in trackings:
        tag_name = item.tag.value if item.tag else "unknown"
        tag_counts[tag_name] = tag_counts.get(tag_name, 0) + 1

    diagnostics_data: dict[str, Any] = {
        "entry": {
            "entry_id": entry.entry_id,
            "version": entry.version,
            "minor_version": entry.minor_version,
            "domain": entry.domain,
            "title": entry.title,
            "state": str(entry.state),
            "unique_id": entry.unique_id,
            "disabled_by": entry.disabled_by.value if entry.disabled_by else None,
            "data": dict(entry.data),
            "options": dict(entry.options),
        },
        "integration": {
            "name": integration.name,
            "version": str(integration.version),
            "domain": integration.domain,
            "documentation": integration.documentation,
            "issue_tracker": integration.issue_tracker,
        },
        "coordinator": {
            "last_update_success": coordinator.last_update_success,
            "update_interval": str(coordinator.update_interval),
            "tracking_count": len(trackings),
            "tag_counts": tag_counts,
        },
        "devices": device_info,
        "error": {
            "last_exception_type": (type(coordinator.last_exception).__name__ if coordinator.last_exception else None),
        },
    }

    return async_redact_data(diagnostics_data, TO_REDACT)
