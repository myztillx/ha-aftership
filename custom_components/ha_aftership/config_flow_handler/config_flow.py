"""Config flow for ha_aftership."""

from collections.abc import Mapping
import hashlib
from typing import Any

from custom_components.ha_aftership.api import (
    AftershipApiClientAuthenticationError,
    AftershipApiClientCommunicationError,
)
from custom_components.ha_aftership.config_flow_handler.schemas import (
    get_reauth_schema,
    get_reconfigure_schema,
    get_user_schema,
)
from custom_components.ha_aftership.config_flow_handler.validators import validate_credentials
from custom_components.ha_aftership.const import DEFAULT_NAME, DOMAIN, LOGGER
from homeassistant import config_entries
from homeassistant.const import CONF_API_KEY
from homeassistant.loader import async_get_loaded_integration


def _unique_id_from_api_key(api_key: str) -> str:
    """Derive a stable, non-secret unique ID from an AfterShip API key."""
    return hashlib.sha256(api_key.encode()).hexdigest()


class AftershipConfigFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Aftership."""

    VERSION = 1

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        """Handle a flow initialized by the user."""
        errors: dict[str, str] = {}

        if user_input is not None:
            api_key = user_input[CONF_API_KEY].strip()
            try:
                await validate_credentials(self.hass, api_key)
            except AftershipApiClientAuthenticationError:
                errors["base"] = "invalid_auth"
            except AftershipApiClientCommunicationError:
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                LOGGER.exception("Unexpected error validating AfterShip credentials")
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(_unique_id_from_api_key(api_key))
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=DEFAULT_NAME,
                    data={CONF_API_KEY: api_key},
                )

        integration = async_get_loaded_integration(self.hass, DOMAIN)
        documentation_url = integration.documentation or "https://github.com/myztillx/ha-aftership"

        return self.async_show_form(
            step_id="user",
            data_schema=get_user_schema(),
            errors=errors,
            description_placeholders={
                "documentation_url": documentation_url,
            },
        )

    async def async_step_reconfigure(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        """Handle reconfiguration of an existing Aftership config entry."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}

        if user_input is not None:
            api_key = user_input[CONF_API_KEY].strip()
            try:
                await validate_credentials(self.hass, api_key)
            except AftershipApiClientAuthenticationError:
                errors["base"] = "invalid_auth"
            except AftershipApiClientCommunicationError:
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                LOGGER.exception("Unexpected error reconfiguring AfterShip credentials")
                errors["base"] = "unknown"
            else:
                new_unique_id = _unique_id_from_api_key(api_key)
                if new_unique_id != entry.unique_id:
                    await self.async_set_unique_id(new_unique_id)
                    self._abort_if_unique_id_configured()

                return self.async_update_reload_and_abort(
                    entry,
                    unique_id=new_unique_id,
                    data_updates={CONF_API_KEY: api_key},
                )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=get_reconfigure_schema(),
            errors=errors,
            description_placeholders={"name": entry.title},
        )

    async def async_step_reauth(
        self,
        entry_data: Mapping[str, Any],
    ) -> config_entries.ConfigFlowResult:
        """Handle reauthentication when credentials are no longer valid."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        """Handle reauthentication confirmation with a new API key."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}

        if user_input is not None:
            api_key = user_input[CONF_API_KEY].strip()
            try:
                await validate_credentials(self.hass, api_key)
            except AftershipApiClientAuthenticationError:
                errors["base"] = "invalid_auth"
            except AftershipApiClientCommunicationError:
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                LOGGER.exception("Unexpected error reauthenticating AfterShip credentials")
                errors["base"] = "unknown"
            else:
                new_unique_id = _unique_id_from_api_key(api_key)
                if new_unique_id != entry.unique_id:
                    await self.async_set_unique_id(new_unique_id)
                    self._abort_if_unique_id_configured()

                return self.async_update_reload_and_abort(
                    entry,
                    unique_id=new_unique_id,
                    data_updates={CONF_API_KEY: api_key},
                )

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=get_reauth_schema(),
            errors=errors,
            description_placeholders={"name": entry.title},
        )


__all__ = ["AftershipConfigFlowHandler"]
