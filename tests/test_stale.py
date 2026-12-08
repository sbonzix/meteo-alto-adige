"""Stale data and last measurement scenarios."""

from datetime import datetime, timedelta, timezone

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.meteo_alto_adige.const import DOMAIN

# Newest fixture measurement: 2026-12-08T22:50:00CET.
MEASURED_AT = datetime(2026, 12, 8, 21, 50, tzinfo=timezone.utc)


async def _setup(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"station_id": "83200MS", "station_name": "Bolzano"},
        unique_id="station_83200MS",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_last_measurement_sensor(hass: HomeAssistant, mock_api) -> None:
    """Given fresh fixture data, When the entry sets up,
    Then the last measurement sensor shows the parsed measurement time."""
    await _setup(hass)

    state = hass.states.get("sensor.bolzano_last_measurement")
    assert state is not None
    assert state.state == MEASURED_AT.isoformat()
    assert hass.states.get("weather.bolzano").attributes["updated"] == MEASURED_AT


async def test_stale_data_makes_entities_unavailable(
    hass: HomeAssistant, mock_api, freezer: FrozenDateTimeFactory
) -> None:
    """Given the fixture data and the clock 5 min after the measurement,
    When the entry sets up,
    Then sensor.bolzano_temperature has a value.
    When the clock moves to 2 h after the measurement and the coordinator refreshes,
    Then sensor.bolzano_temperature is unavailable."""
    await _setup(hass)
    assert hass.states.get("sensor.bolzano_temperature").state == "-1.4"

    freezer.move_to(MEASURED_AT + timedelta(hours=2))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    assert hass.states.get("sensor.bolzano_temperature").state == STATE_UNAVAILABLE
    assert hass.states.get("weather.bolzano").state == STATE_UNAVAILABLE


async def test_stale_data_at_setup_retries_entry(
    hass: HomeAssistant, mock_api, freezer: FrozenDateTimeFactory
) -> None:
    """Given fixture data 2 h old, When the entry sets up,
    Then the entry waits for a retry and creates no entities."""
    freezer.move_to(MEASURED_AT + timedelta(hours=2))
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"station_id": "83200MS", "station_name": "Bolzano"},
        unique_id="station_83200MS",
    )
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert entry.state is ConfigEntryState.SETUP_RETRY
    assert hass.states.get("sensor.bolzano_temperature") is None
