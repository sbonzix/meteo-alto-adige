"""Diagnostics download."""

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.components.diagnostics import (
    get_diagnostics_for_config_entry,
)

from custom_components.meteo_alto_adige.const import DOMAIN

from .conftest import load_fixture_json


async def test_diagnostics(hass: HomeAssistant, hass_client, mock_api) -> None:
    """Given the entry is set up with the recorded fixtures,
    When diagnostics are downloaded,
    Then they hold the station id, the temperature and the raw payload.
    """
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"station_id": "83200MS", "station_name": "Bolzano"},
        unique_id="station_83200MS",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    result = await get_diagnostics_for_config_entry(hass, hass_client, entry)

    assert result["entry"]["data"]["station_id"] == "83200MS"
    assert result["data"]["temperature"] == -1.4
    assert sorted(result["data"]["sensor_types"]) == sorted(
        row["TYPE"] for row in load_fixture_json("sensors_83200MS.json")
    )
    assert result["coordinator"]["last_update_success"] is True
    assert result["coordinator"]["last_exception"] is None
    assert result["raw_sensors_payload"] == load_fixture_json(
        "sensors_83200MS.json"
    )
