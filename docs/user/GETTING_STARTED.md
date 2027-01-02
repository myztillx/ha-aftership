# Getting started with Aftership

This guide walks you through installing, setting up, troubleshooting, and removing the Aftership custom integration in Home Assistant.

## Prerequisites

- Home Assistant `2026.10.0` or newer.
- An [AfterShip](https://www.aftership.com/) account.
- An AfterShip Tracking API key. You can create one in the AfterShip admin portal under **Settings** > **API keys**.
- [HACS](https://hacs.xyz/) installed (for recommended installation).

## Installation

### Via HACS (recommended)

1. Open **HACS** in Home Assistant.
2. Open the three-dots menu in the top-right corner and select **Custom repositories**.
3. Add `https://github.com/myztillx/ha-aftership` with category **Integration**, then select **Add**.
4. Search for **Aftership** in HACS and select **Download**.
5. Restart Home Assistant.

### Manual installation

1. Download the latest archive from the [GitHub releases page](https://github.com/myztillx/ha-aftership/releases).
2. Extract the `custom_components/ha_aftership/` folder into `<config>/custom_components/ha_aftership/`.
3. Restart Home Assistant.

## Initial setup

1. Go to **Settings** > **Devices & services**.
2. Select **Add integration**.
3. Search for **Aftership** and select it.
4. Enter your AfterShip **API key**.
5. Select **Submit**. Home Assistant validates your API key against the AfterShip API before creating the entry.

## What gets created

After setup completes, Home Assistant creates one **Aftership** service device with three sensor entities:

- **Total packages** (`sensor.aftership_total_packages`): Total number of tracked shipments.
- **In-transit packages** (`sensor.aftership_in_transit_packages`): Count of shipments with tag `Pending`, `InTransit`, or `OutForDelivery`.
- **Delivered packages** (`sensor.aftership_delivered_packages`): Count of shipments with tag `Delivered`.

Each sensor includes a `trackings` state attribute listing the matching shipments and their checkpoints.

## Troubleshooting

### Invalid API key

If setup fails with an authentication error or Home Assistant prompts you to reauthenticate:

1. Verify that your API key is active in the AfterShip admin portal and has Tracking API permissions.
2. Confirm there are no extra characters when copying the key.
3. Reauthenticate from the prompt in **Settings** > **Devices & services**, or select **Reconfigure** from the entry menu to enter a new key.

### Failed to connect or sensors unavailable

1. Confirm your Home Assistant instance can reach `https://api.aftership.com`.
2. Check if you have hit an AfterShip API rate limit. When rate-limited, the integration backs off automatically.
3. Review **Settings** > **System** > **Logs** for error details.

### Enable debug logging

Add the following to your `configuration.yaml` and restart Home Assistant:

```yaml
logger:
  default: warning
  logs:
    custom_components.ha_aftership: debug
```

## Removing the integration

This integration follows standard Home Assistant removal:

1. Go to **Settings** > **Devices & services**.
2. Select **Aftership**.
3. Next to the integration entry, open the three-dots menu and select **Delete**.
4. Confirm deletion to remove the config entry, its device, and all associated entities.
5. If you no longer plan to use the integration, remove **Aftership** from HACS (or delete `custom_components/ha_aftership/`) and restart Home Assistant.

## Next steps

- [Configuration reference](./CONFIGURATION.md)
- [Automation and dashboard examples](./EXAMPLES.md)
- [Report an issue on GitHub](https://github.com/myztillx/ha-aftership/issues)
