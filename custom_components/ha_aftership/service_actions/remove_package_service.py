"""Handler for the ha_aftership.remove_package service action."""

import asyncio
from typing import Final

import probatio

from custom_components.ha_aftership.api import AftershipApiClientAuthenticationError, AftershipApiClientError
from custom_components.ha_aftership.const import ATTR_TRACKING_NUMBER, DOMAIN
from custom_components.ha_aftership.data import AftershipConfigEntry
from homeassistant.const import ATTR_CONFIG_ENTRY_ID
from homeassistant.core import ServiceCall
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv, service

REFRESH_DELAY_SECONDS: Final = 10

SERVICE_REMOVE_PACKAGE_SCHEMA: Final = probatio.Schema(
    {
        probatio.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        probatio.Required(ATTR_TRACKING_NUMBER): cv.string,
    }
)


async def _async_delayed_refresh(entry: AftershipConfigEntry) -> None:
    """Wait briefly for AfterShip indexing before refreshing coordinator data."""
    if REFRESH_DELAY_SECONDS > 0:
        await asyncio.sleep(REFRESH_DELAY_SECONDS)
    await entry.runtime_data.coordinator.async_request_refresh()


async def async_handle_remove_package(call: ServiceCall) -> None:
    """Handle the remove_package service action call."""
    tracking_number: str = call.data[ATTR_TRACKING_NUMBER]

    entry: AftershipConfigEntry = service.async_get_config_entry(
        call.hass,
        DOMAIN,
        call.data[ATTR_CONFIG_ENTRY_ID],
    )

    coordinator_data = entry.runtime_data.coordinator.data
    if not coordinator_data or not coordinator_data.data or not coordinator_data.data.trackings:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="no_tracking_data",
        )

    tracking_id = next(
        (pkg.id for pkg in coordinator_data.data.trackings if pkg.tracking_number == tracking_number and pkg.id),
        None,
    )
    if not tracking_id:
        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="tracking_not_found",
            translation_placeholders={"tracking_number": tracking_number},
        )

    try:
        await entry.runtime_data.client.async_remove_tracking_by_id(tracking_id)
    except AftershipApiClientAuthenticationError as err:
        entry.async_start_reauth(call.hass)
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="authentication_failed",
        ) from err
    except AftershipApiClientError as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="remove_package_failed",
            translation_placeholders={"error": str(err)},
        ) from err

    entry.async_create_task(
        call.hass,
        _async_delayed_refresh(entry),
        name=f"{DOMAIN}_refresh_after_remove",
    )
