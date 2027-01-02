"""Config flow schemas for ha_aftership."""

import probatio

from homeassistant.const import CONF_API_KEY
from homeassistant.helpers import selector

_API_KEY_SELECTOR = selector.TextSelector(
    selector.TextSelectorConfig(
        type=selector.TextSelectorType.PASSWORD,
    ),
)


def get_user_schema() -> probatio.Schema:
    """Return the schema for the initial user setup step."""
    return probatio.Schema(
        {
            probatio.Required(probatio.Secret(CONF_API_KEY)): _API_KEY_SELECTOR,
        },
    )


def get_reconfigure_schema() -> probatio.Schema:
    """Return the schema for the reconfigure step."""
    return probatio.Schema(
        {
            probatio.Required(probatio.Secret(CONF_API_KEY)): _API_KEY_SELECTOR,
        },
    )


def get_reauth_schema() -> probatio.Schema:
    """Return the schema for the reauthentication step."""
    return probatio.Schema(
        {
            probatio.Required(probatio.Secret(CONF_API_KEY)): _API_KEY_SELECTOR,
        },
    )


__all__ = [
    "get_reauth_schema",
    "get_reconfigure_schema",
    "get_user_schema",
]
