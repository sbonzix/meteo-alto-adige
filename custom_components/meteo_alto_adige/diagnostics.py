"""Diagnostics for Meteo Alto Adige."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry.

    Nothing is redacted: the entry holds only a public station id and name.
    Datetimes in the data are serialized by the HA diagnostics JSON encoder.
    """
    coordinator = entry.runtime_data
    interval = coordinator.update_interval

    return {
        "entry": {
            "data": dict(entry.data),
            "options": dict(entry.options),
        },
        "coordinator": {
            "last_update_success": coordinator.last_update_success,
            "last_exception": (
                str(coordinator.last_exception)
                if coordinator.last_exception
                else None
            ),
            "update_interval": (
                interval.total_seconds() if interval else None
            ),
        },
        "data": coordinator.data,
        "raw_sensors_payload": coordinator.client.last_sensors_payload,
    }
