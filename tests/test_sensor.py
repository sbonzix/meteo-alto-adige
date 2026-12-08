"""Sensor metadata and unique ID scenarios."""

from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass
from homeassistant.const import DEGREE, UnitOfIrradiance, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.meteo_alto_adige.const import DOMAIN, SENSORS_URL, STATIONS_URL
from custom_components.meteo_alto_adige.entity import ATTRIBUTION

from .conftest import load_fixture_json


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


async def test_unique_ids_unchanged(hass: HomeAssistant, mock_api) -> None:
    """Given the entry sets up,
    Then weather and temperature keep their unique IDs on one station device."""
    entry = await _setup(hass)
    registry = er.async_get(hass)

    weather = registry.async_get("weather.bolzano")
    temperature = registry.async_get("sensor.bolzano_temperature")
    assert weather.unique_id == f"{entry.entry_id}_weather"
    assert temperature.unique_id == f"{entry.entry_id}_temperature"

    device = dr.async_get(hass).async_get_device_by_identifier(
        (DOMAIN, "83200MS"), entry.entry_id
    )
    assert device is not None
    assert weather.device_id == temperature.device_id == device.id


async def test_sensor_metadata(hass: HomeAssistant, mock_api) -> None:
    """Given the entry sets up,
    Then duration, irradiance and wind bearing sensors carry device classes and units."""
    await _setup(hass)

    sunshine = hass.states.get("sensor.bolzano_sunshine_duration").attributes
    assert sunshine["device_class"] == SensorDeviceClass.DURATION
    assert sunshine["unit_of_measurement"] == UnitOfTime.SECONDS

    radiation = hass.states.get("sensor.bolzano_solar_radiation").attributes
    assert radiation["device_class"] == SensorDeviceClass.IRRADIANCE
    assert radiation["unit_of_measurement"] == UnitOfIrradiance.WATTS_PER_SQUARE_METER

    bearing = hass.states.get("sensor.bolzano_wind_bearing")
    assert bearing.attributes["device_class"] == SensorDeviceClass.WIND_DIRECTION
    assert bearing.attributes["state_class"] == SensorStateClass.MEASUREMENT_ANGLE
    assert bearing.attributes["unit_of_measurement"] == DEGREE
    assert bearing.attributes["attribution"] == ATTRIBUTION


async def test_snow_height_sensor(hass: HomeAssistant, mock_api) -> None:
    """Given the 45200SF payload, When the entry sets up,
    Then the snow height sensor shows 21.8 cm."""
    mock_api.clear_requests()
    mock_api.get(STATIONS_URL, json=load_fixture_json("stations.json"))
    mock_api.get(SENSORS_URL, json=load_fixture_json("sensors_45200SF.json"))
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"station_id": "45200SF", "station_name": "Casies Malga Pfinn"},
        unique_id="station_45200SF",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    snow = hass.states.get("sensor.casies_malga_pfinn_snow_height")
    assert snow.state == "21.8"
    assert snow.attributes["unit_of_measurement"] == "cm"
    assert snow.attributes["device_class"] == SensorDeviceClass.DISTANCE
