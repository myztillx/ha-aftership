# Configuration reference

This page describes the configuration parameters, actions, polling behavior, and diagnostics provided by the Aftership integration.

## Configuration parameters

Aftership is configured through the Home Assistant UI. YAML configuration is not supported.

| Parameter               | Type            | Required | Description                      |
| ----------------------- | --------------- | -------- | -------------------------------- |
| **API key** (`api_key`) | string (secret) | Yes      | Your AfterShip Tracking API key. |

### Reconfiguring your API key

To replace your API key without deleting the integration:

1. Go to **Settings** > **Devices & services** > **Aftership**.
2. Open the three-dots menu next to your entry and select **Reconfigure**.
3. Enter the new **API key** and select **Submit**.

### Reauthentication

If AfterShip rejects your API key with an authentication error (`401` or `403`), Home Assistant automatically prompts you to reauthenticate. Select **Reconfigure** on the notification card and enter a valid API key.

## Data updates

The integration polls the AfterShip Tracking API every **15 minutes**. All three package sensors share a single API request per poll cycle.

When you call `ha_aftership.add_package` or `ha_aftership.remove_package`, the integration automatically schedules a refresh 10 seconds later so your sensors reflect the change.

To use a custom update schedule:

1. Go to **Settings** > **Devices & services** > **Aftership**.
2. Open the three-dots menu on the entry and select **System options**.
3. Turn off **Enable polling for updates**.
4. Create an automation that calls the `homeassistant.update_entity` action on your desired schedule.

## Actions

### `ha_aftership.add_package`

Adds a tracking number to your AfterShip account.

| Field             | Type   | Required | Description                                                                                                            |
| ----------------- | ------ | -------- | ---------------------------------------------------------------------------------------------------------------------- |
| `config_entry_id` | string | Yes      | Target Aftership integration entry.                                                                                    |
| `tracking_number` | string | Yes      | Tracking number of the shipment.                                                                                       |
| `title`           | string | No       | Optional friendly name for the shipment.                                                                               |
| `courier`         | string | No       | Optional AfterShip courier slug (for example, `ups`, `usps`, `fedex`). If omitted, AfterShip auto-detects the courier. |

```yaml
action: ha_aftership.add_package
data:
  config_entry_id: "01JEXAMPLEENTRYID000000000"
  tracking_number: "1Z999AA10123456784"
  title: "Desk lamp"
  courier: "ups"
```

### `ha_aftership.remove_package`

Removes an existing tracked package from your AfterShip account. The tracking number must be present in the current coordinator data so its AfterShip tracking ID can be resolved.

| Field             | Type   | Required | Description                                |
| ----------------- | ------ | -------- | ------------------------------------------ |
| `config_entry_id` | string | Yes      | Target Aftership integration entry.        |
| `tracking_number` | string | Yes      | Tracking number of the shipment to remove. |

```yaml
action: ha_aftership.remove_package
data:
  config_entry_id: "01JEXAMPLEENTRYID000000000"
  tracking_number: "1Z999AA10123456784"
```

## Diagnostics

You can download diagnostic information when reporting issues:

1. Go to **Settings** > **Devices & services** > **Aftership**.
2. Open the three-dots menu on the entry and select **Download diagnostics**.

Diagnostics include entry metadata, coordinator status, tracking counts grouped by tag, and device/entity registry summaries. Sensitive fields such as `api_key` and `unique_id` are automatically redacted.

## Related documentation

- [Getting started](./GETTING_STARTED.md)
- [Examples](./EXAMPLES.md)
- [GitHub issues](https://github.com/myztillx/ha-aftership/issues)
