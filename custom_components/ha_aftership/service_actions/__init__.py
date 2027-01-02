"""Service actions package for ha_aftership."""

from typing import TYPE_CHECKING

from custom_components.ha_aftership.const import DOMAIN, LOGGER, SERVICE_ADD_PACKAGE, SERVICE_REMOVE_PACKAGE
from custom_components.ha_aftership.service_actions.add_package_service import (
    SERVICE_ADD_PACKAGE_SCHEMA,
    async_handle_add_package,
)
from custom_components.ha_aftership.service_actions.remove_package_service import (
    SERVICE_REMOVE_PACKAGE_SCHEMA,
    async_handle_remove_package,
)
from homeassistant.core import callback

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register service actions for ha_aftership."""
    if not hass.services.has_service(DOMAIN, SERVICE_ADD_PACKAGE):
        hass.services.async_register(
            DOMAIN,
            SERVICE_ADD_PACKAGE,
            async_handle_add_package,
            schema=SERVICE_ADD_PACKAGE_SCHEMA,
        )

    if not hass.services.has_service(DOMAIN, SERVICE_REMOVE_PACKAGE):
        hass.services.async_register(
            DOMAIN,
            SERVICE_REMOVE_PACKAGE,
            async_handle_remove_package,
            schema=SERVICE_REMOVE_PACKAGE_SCHEMA,
        )

    LOGGER.debug("Registered service actions for %s", DOMAIN)
