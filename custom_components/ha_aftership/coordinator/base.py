"""DataUpdateCoordinator for ha_aftership."""

from typing import TYPE_CHECKING

from tracking import GetTrackingsResponse

from custom_components.ha_aftership.api import (
    AftershipApiClientAuthenticationError,
    AftershipApiClientCommunicationError,
    AftershipApiClientError,
    AftershipApiClientRateLimitError,
)
from custom_components.ha_aftership.const import DOMAIN, LOGGER, UPDATE_INTERVAL
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

if TYPE_CHECKING:
    from custom_components.ha_aftership.data import AftershipConfigEntry
    from homeassistant.core import HomeAssistant

MIN_RETRY_AFTER_SECONDS = 5.0


class AftershipDataUpdateCoordinator(DataUpdateCoordinator[GetTrackingsResponse]):
    """Coordinator managing AfterShip tracking data updates."""

    config_entry: AftershipConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: AftershipConfigEntry,
    ) -> None:
        """Initialize the AfterShip coordinator."""
        super().__init__(
            hass=hass,
            logger=LOGGER,
            name=DOMAIN,
            config_entry=config_entry,
            update_interval=UPDATE_INTERVAL,
            always_update=False,
        )

    async def _async_update_data(self) -> GetTrackingsResponse:
        """Fetch tracking data from the AfterShip API."""
        try:
            return await self.config_entry.runtime_data.client.async_get_trackings()
        except AftershipApiClientAuthenticationError as err:
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN,
                translation_key="authentication_failed",
            ) from err
        except AftershipApiClientRateLimitError as err:
            retry_after = err.retry_after
            if retry_after is not None:
                max_wait = UPDATE_INTERVAL.total_seconds()
                retry_after = max(MIN_RETRY_AFTER_SECONDS, min(retry_after, max_wait))
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="update_failed",
                retry_after=retry_after,
            ) from err
        except (AftershipApiClientCommunicationError, AftershipApiClientError) as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="update_failed",
            ) from err
