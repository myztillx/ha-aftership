"""Constants for ha_aftership."""

from datetime import timedelta
from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "ha_aftership"
ATTRIBUTION = "Data provided by AfterShip"
DEFAULT_NAME = "Aftership"

# Polling interval for package tracking updates
UPDATE_INTERVAL = timedelta(minutes=15)

# Service action names and attribute keys
SERVICE_ADD_PACKAGE = "add_package"
SERVICE_REMOVE_PACKAGE = "remove_package"

ATTR_TRACKING_NUMBER = "tracking_number"
ATTR_TITLE = "title"
ATTR_COURIER = "courier"
