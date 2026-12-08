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


async def _setup_station(
    hass: HomeAssistant, mock_api, station_id: str, name: str
) -> MockConfigEntry:
    mock_api.clear_requests()
    mock_api.get(STATIONS_URL, json=load_fixture_json("stations.json"))
    mock_api.get(SENSORS_URL, json=load_fixture_json(f"sensors_{station_id}.json"))
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"station_id": station_id, "station_name": name},
        unique_id=f"station_{station_id}",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_snow_height_sensor(hass: HomeAssistant, mock_api) -> None:
    """Given the 45200SF payload, When the entry sets up,
    Then the snow height sensor shows 21.8 cm and no pressure sensor exists."""
    await _setup_station(hass, mock_api, "45200SF", "Casies Malga Pfinn")

    snow = hass.states.get("sensor.casies_malga_pfinn_snow_height")
    assert snow.state == "21.8"
    assert snow.attributes["unit_of_measurement"] == "cm"
    assert snow.attributes["device_class"] == SensorDeviceClass.DISTANCE
    assert hass.states.get("sensor.casies_malga_pfinn_pressure") is None


async def test_wind_station_creates_only_reported_sensors(
    hass: HomeAssistant, mock_api
) -> None:
    """Given the 82500WS payload without pressure and snow height,
    When the entry sets up,
    Then no pressure, solar, sunshine, precipitation or snow sensor exists,
    the temperature sensor shows -1.5,
    and the weather and last measurement entities exist."""
    entry = await _setup_station(hass, mock_api, "82500WS", "Wind")
    registry = er.async_get(hass)

    unique_ids = {
        e.unique_id.removeprefix(f"{entry.entry_id}_")
        for e in er.async_entries_for_config_entry(registry, entry.entry_id)
        if e.domain == "sensor"
    }
    assert unique_ids == {
        "temperature",
        "humidity",
        "wind_speed",
        "wind_gust",
        "wind_bearing",
        "last_measurement",
    }

    temperature = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{entry.entry_id}_temperature"
    )
    assert hass.states.get(temperature).state == "-1.5"
    assert registry.async_get_entity_id("weather", DOMAIN, f"{entry.entry_id}_weather")
    last = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{entry.entry_id}_last_measurement"
    )
    assert hass.states.get(last) is not None


async def test_unreported_sensor_registry_entry_removed(
    hass: HomeAssistant, mock_api
) -> None:
    """Given the 83200MS entry has a registry entry for snow_height from 0.7-dev,
    When the entry sets up,
    Then that registry entry is removed, the weather entity stays,
    and the 9 reported sensors plus last measurement keep their unique IDs."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"station_id": "83200MS", "station_name": "Bolzano"},
        unique_id="station_83200MS",
    )
    entry.add_to_hass(hass)
    registry = er.async_get(hass)
    snow = registry.async_get_or_create(
        "sensor",
        DOMAIN,
        f"{entry.entry_id}_snow_height",
        config_entry=entry,
        suggested_object_id="bolzano_snow_height",
    )

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert registry.async_get(snow.entity_id) is None
    assert hass.states.get(snow.entity_id) is None
    sensor_ids = {
        e.unique_id
        for e in er.async_entries_for_config_entry(registry, entry.entry_id)
        if e.domain == "sensor"
    }
    assert sensor_ids == {
        f"{entry.entry_id}_{key}"
        for key in (
            "temperature",
            "humidity",
            "pressure",
            "precipitation",
            "sunshine_duration",
            "wind_speed",
            "wind_gust",
            "wind_bearing",
            "solar_radiation",
            "last_measurement",
        )
    }
    assert registry.async_get("weather.bolzano") is not None
