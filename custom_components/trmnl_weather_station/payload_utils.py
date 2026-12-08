"""Utilities for creating and managing sensor payloads."""

from __future__ import annotations

import json
import logging

_LOGGER = logging.getLogger(__name__)


def round_sensor_value(value, decimal_places=1):
    """Round sensor value to specified decimal places, preserving whole numbers as integers."""
    if value is None:
        return None

    try:
        float_value = float(value)
        rounded_value = round(float_value, decimal_places)

        if rounded_value == int(rounded_value):
            return int(rounded_value)

        return rounded_value
    except (ValueError, TypeError):
        _LOGGER.debug("Could not round value '%s', returning original", value)
        return value


def create_entity_payload(
    state,
    sensor_type="additional",
    custom_name=None,
    include_id=False,
    decimal_places=1,
) -> dict:
    """Create a payload for a single sensor entity."""
    if not state:
        return None

    entity_parts = state.entity_id.split(".")
    if len(entity_parts) < 2:
        return None

    entity_name = entity_parts[1]
    friendly_name = state.attributes.get("friendly_name", "")

    rounded_value = round_sensor_value(state.state, decimal_places)

    payload = {
        "v": rounded_value,
        "t": sensor_type,
    }

    if include_id:
        payload["id"] = entity_name

    if "unit_of_measurement" in state.attributes:
        units_parts = state.attributes.get("unit_of_measurement","").split(":")
        if len(units_parts) > 1:
            payload["u"] = units_parts[1]
        if len(units_parts) > 0:
            payload["u"] = units_parts[0]


    if custom_name and custom_name.strip():
        payload["n"] = custom_name.strip()
    elif friendly_name:
        clean_name = friendly_name
        for word in ["sensor", "Sensor", "Module", "module"]:
            clean_name = clean_name.replace(word, "").strip()
        payload["n"] = clean_name
    else:
        payload["n"] = entity_name.replace("_", " ").title()

#    if "icon" in state.attributes:
#        icon = state.attributes.get("icon")
#        if icon:
#            payload["i"] = icon
#            _LOGGER.debug("Added icon '%s' for entity %s", icon, state.entity_id)

    battery = state.attributes.get("battery_percent")
    if battery is not None and float(battery) < 25:
        payload["bat"] = round_sensor_value(battery, decimal_places)

    device_class = state.attributes.get("device_class")
    if device_class is not None:
        payload["dc"] = device_class
        if device_class == 'humidity':
            payload["dc"] = "water-percent"

        if device_class == 'wind_speed':
            payload["dc"] = "weather-windy"

        if device_class == 'precipitation_intensity':
            payload["dc"] = "weather-rainy"

        if device_class == 'thermometer':
            payload["dc"] = "tm"

        if device_class == 'temperature':
            payload["dc"] = "tm"

    custom_label = state.attributes.get("custom_label")
    if custom_label is not None:
        payload["dc"] = custom_label
        if custom_label == 'humidity':
            payload["dc"] = "water-percent"

        if custom_label == 'wind_speed':
            payload["dc"] = "weather-windy"

        if custom_label == 'precipitation_intensity':
            payload["dc"] = "weather-rainy"

        if custom_label == 'thermometer':
            payload["dc"] = "tm"

        if custom_label == 'temperature':
            payload["dc"] = "tm"

    if "temperature" in state.attributes:
        payload["th"] = str(state.attributes.get("temperature"))

    if "templow" in state.attributes:
        payload["tl"] = str(state.attributes.get("templow"))
#        payload["th"] = payload["th"] + ":" + state.attributes.get("templow")

    if "humidity" in state.attributes:
        payload["hum"] = state.attributes.get("humidity")

    _LOGGER.debug(
        "Created payload for %s (%s): %s", state.entity_id, sensor_type, payload
    )
    return payload


def estimate_payload_size(payload):
    """Estimate the size of the payload in bytes."""
    return len(json.dumps(payload))
