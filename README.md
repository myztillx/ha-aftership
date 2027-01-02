# Aftership

[![GitHub Release][releases-shield]][releases]
[![GitHub Activity][commits-shield]][commits]
[![License][license-shield]](LICENSE)
[![HACS][hacsbadge]][hacs]
![Project Maintenance][maintenance-shield]

The **Aftership** custom integration connects [AfterShip](https://www.aftership.com/) to Home Assistant so you can track your incoming and delivered shipments from your dashboards and automations.

## Features

- **UI configuration**: Set up, reconfigure, and reauthenticate through the Home Assistant UI using your AfterShip Tracking API key.
- **Package count sensors**: Track total packages, in-transit packages (pending, in transit, and out for delivery), and delivered packages.
- **Detailed shipment attributes**: Inspect tracking numbers, courier slugs, current statuses, estimated delivery dates, and checkpoint histories directly on each sensor.
- **Package management actions**: Add new tracking numbers or remove existing packages from AfterShip through Home Assistant automations and scripts.
- **Diagnostics**: Download redacted diagnostic reports for troubleshooting.

## Use cases

- Send a notification when a package is delivered or its status changes.
- Display a summary of active shipments and estimated delivery dates on your dashboard.
- Automatically add tracking numbers to AfterShip from scripts, voice assistants, or companion apps.

## Prerequisites

- Home Assistant `2026.10.0` or newer.
- An [AfterShip](https://www.aftership.com/) account with a Tracking API key (created in the AfterShip admin portal under API keys).

## Installation

### Via HACS (recommended)

Select the badge below to open this repository in HACS:

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=myztillx&repository=ha-aftership&category=integration)

1. Select **Download** to install the integration.
2. Restart Home Assistant.

### Manual installation

1. Download the `custom_components/ha_aftership/` folder from the [latest release][releases].
2. Copy it to `<config>/custom_components/ha_aftership/` in your Home Assistant configuration directory.
3. Restart Home Assistant.

## Configuration

Select the badge below to start the setup flow:

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=ha_aftership)

Or configure manually:

1. Go to **Settings** > **Devices & services**.
2. Select **Add integration** and search for **Aftership**.
3. Enter your **API key** and select **Submit**.

| Parameter   | Required | Description                      |
| ----------- | -------- | -------------------------------- |
| **API key** | Yes      | Your AfterShip Tracking API key. |

To rotate your API key later, go to **Settings** > **Devices & services** > **Aftership**, open the three-dots menu on the entry, and select **Reconfigure**. If your key expires or is revoked, Home Assistant prompts you to reauthenticate automatically.

## Supported functionality

### Sensors

All sensors are grouped under the **Aftership** service device and exclude their volatile `trackings` attribute from recorder history.

| Entity                  | Description                                                  | State              |
| ----------------------- | ------------------------------------------------------------ | ------------------ |
| **Total packages**      | All tracked shipments returned by AfterShip                  | Number of packages |
| **In-transit packages** | Shipments tagged `Pending`, `InTransit`, or `OutForDelivery` | Number of packages |
| **Delivered packages**  | Shipments tagged `Delivered`                                 | Number of packages |

Each sensor exposes a `trackings` attribute containing a list of matching shipments with `tracking_number`, `slug`, `tag`, `subtag`, `title`, `created_at`, `updated_at`, `expected_delivery`, and `checkpoints`.

### Actions

#### `ha_aftership.add_package`

Adds a package tracking number to AfterShip and schedules a refresh of the tracking sensors.

| Field             | Required | Description                                               |
| ----------------- | -------- | --------------------------------------------------------- |
| `config_entry_id` | Yes      | The Aftership integration entry to add the package to.    |
| `tracking_number` | Yes      | The tracking number of the package to add.                |
| `title`           | No       | An optional friendly name for the package.                |
| `courier`         | No       | An optional AfterShip courier slug (for example, `usps`). |

```yaml
action: ha_aftership.add_package
data:
  config_entry_id: "01JEXAMPLEENTRYID000000000"
  tracking_number: "1Z999AA10123456784"
  title: "New headphones"
  courier: "ups"
```

#### `ha_aftership.remove_package`

Removes a tracked package from AfterShip by its tracking number and schedules a refresh of the tracking sensors.

| Field             | Required | Description                                                 |
| ----------------- | -------- | ----------------------------------------------------------- |
| `config_entry_id` | Yes      | The Aftership integration entry to remove the package from. |
| `tracking_number` | Yes      | The tracking number of the package to remove.               |

```yaml
action: ha_aftership.remove_package
data:
  config_entry_id: "01JEXAMPLEENTRYID000000000"
  tracking_number: "1Z999AA10123456784"
```

## Data updates

This integration uses cloud polling and fetches tracking updates from the AfterShip API every **15 minutes**. After calling `ha_aftership.add_package` or `ha_aftership.remove_package`, a refresh is triggered automatically after a 10-second delay so AfterShip has time to index the change.

If you need a custom polling schedule, disable automatic polling under **System options** for the integration entry and call `homeassistant.update_entity` from an automation.

## Known limitations

- Requires an active AfterShip Tracking API key; webhooks and push updates are not supported.
- Adding or removing packages via actions relies on AfterShip's Tracking API plan quotas and rate limits.
- Each AfterShip API key can only be configured once.

## Troubleshooting

- **Authentication failed**: If your API key expires or is revoked, Home Assistant creates a reauthentication prompt under **Settings** > **Devices & services**. You can also update the key manually via **Reconfigure**.
- **Sensors unavailable**: Verify your Home Assistant host has internet access to `https://api.aftership.com` and check **Settings** > **System** > **Logs**.
- **Debug logging**: Add the following to `configuration.yaml` and restart Home Assistant:

```yaml
logger:
  default: warning
  logs:
    custom_components.ha_aftership: debug
```

- **Diagnostics**: Go to **Settings** > **Devices & services** > **Aftership**, open the three-dots menu on the entry, and select **Download diagnostics**. Sensitive values such as your API key are automatically redacted.

## Removing the integration

1. Go to **Settings** > **Devices & services**.
2. Select **Aftership**.
3. Open the three-dots menu next to the entry and select **Delete**.
4. Confirm deletion.
5. (Optional) Uninstall the integration from HACS or delete `custom_components/ha_aftership/` and restart Home Assistant.

## Documentation

- [Getting started](docs/user/GETTING_STARTED.md)
- [Configuration reference](docs/user/CONFIGURATION.md)
- [Examples](docs/user/EXAMPLES.md)

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

**Made by [@myztillx][user_profile]**

[commits-shield]: https://img.shields.io/github/commit-activity/y/myztillx/ha-aftership.svg?style=for-the-badge
[commits]: https://github.com/myztillx/ha-aftership/commits/main
[hacs]: https://github.com/hacs/integration
[hacsbadge]: https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge
[license-shield]: https://img.shields.io/github/license/myztillx/ha-aftership.svg?style=for-the-badge
[maintenance-shield]: https://img.shields.io/badge/maintainer-%40myztillx-blue.svg?style=for-the-badge
[releases-shield]: https://img.shields.io/github/release/myztillx/ha-aftership.svg?style=for-the-badge
[releases]: https://github.com/myztillx/ha-aftership/releases
[user_profile]: https://github.com/myztillx
