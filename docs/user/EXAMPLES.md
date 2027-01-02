# Examples

This page provides ready-to-use automation and dashboard examples for the Aftership custom integration.

Replace entity IDs and `config_entry_id` values with those from your Home Assistant instance.

## Automations

### Notify when a package is delivered

```yaml
automation:
  - alias: "Notify when an AfterShip package is delivered"
    trigger:
      - trigger: state
        entity_id: sensor.aftership_delivered_packages
    condition:
      - condition: template
        value_template: >-
          {{ trigger.to_state.state | int(0) > trigger.from_state.state | int(0) }}
    action:
      - action: notify.notify
        data:
          title: "Package delivered"
          message: >-
            You now have {{ states('sensor.aftership_delivered_packages') }} delivered package(s) tracked in AfterShip.
```

### Add a package from an input helper

```yaml
automation:
  - alias: "Add package to AfterShip from input text"
    trigger:
      - trigger: state
        entity_id: input_button.add_aftership_package
    action:
      - action: ha_aftership.add_package
        data:
          config_entry_id: "01JEXAMPLEENTRYID000000000"
          tracking_number: "{{ states('input_text.package_tracking_number') }}"
          title: "{{ states('input_text.package_title') }}"
```

### Remove a package

```yaml
script:
  remove_tracked_package:
    alias: "Remove package from AfterShip"
    sequence:
      - action: ha_aftership.remove_package
        data:
          config_entry_id: "01JEXAMPLEENTRYID000000000"
          tracking_number: "1Z999AA10123456784"
```

## Dashboard cards

### Package summary card

```yaml
type: entities
title: Packages
entities:
  - entity: sensor.aftership_total_packages
  - entity: sensor.aftership_in_transit_packages
  - entity: sensor.aftership_delivered_packages
```

### Active shipments list (Markdown card)

```yaml
type: markdown
title: In-transit shipments
content: |-
  {% set items = state_attr('sensor.aftership_in_transit_packages', 'trackings') or [] %}
  {% if items %}
    {% for pkg in items %}
  - **{{ pkg.title or pkg.tracking_number }}** ({{ pkg.slug or 'Unknown courier' }}): {{ pkg.tag }}
    {%- if pkg.expected_delivery %} — ETA: {{ pkg.expected_delivery }}{% endif %}
    {% endfor %}
  {% else %}
  No packages currently in transit.
  {% endif %}
```

## Related documentation

- [Getting started](./GETTING_STARTED.md)
- [Configuration reference](./CONFIGURATION.md)
- [GitHub issues](https://github.com/myztillx/ha-aftership/issues)
