"""Credential validators for ha_aftership config flow."""

from typing import TYPE_CHECKING

from custom_components.ha_aftership.api import AftershipApiClient

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant


async def validate_credentials(hass: HomeAssistant, api_key: str) -> None:
    """Validate an AfterShip API key against the AfterShip API."""
    client = AftershipApiClient(hass, api_key)
    await client.async_test_connection()


__all__ = ["validate_credentials"]
