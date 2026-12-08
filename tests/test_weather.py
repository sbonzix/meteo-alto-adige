"""Weather entity scenarios: follow the forecast source."""

from homeassistant.components.weather import WeatherEntityFeature
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.meteo_alto_adige.const import CONF_FORECAST_ENTITY, DOMAIN

SOURCE = "weather.source"
DAILY = int(WeatherEntityFeature.FORECAST_DAILY)


async def _setup(hass: HomeAssistant, options: dict | None = None) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={"station_id": "83200MS", "station_name": "Bolzano"},
        options=options or {},
        unique_id="station_83200MS",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _set_source(hass: HomeAssistant, entity_id: str, condition: str) -> None:
    hass.states.async_set(entity_id, condition, {"supported_features": DAILY})


async def test_follows_source_condition(hass: HomeAssistant, mock_api) -> None:
    """Given the source state "sunny",
    When the source changes to "rainy",
    Then weather.bolzano becomes "rainy" without a coordinator refresh."""
    _set_source(hass, SOURCE, "sunny")
    await _setup(hass, {CONF_FORECAST_ENTITY: SOURCE})
    assert hass.states.get("weather.bolzano").state == "sunny"
    api_calls = mock_api.call_count

    _set_source(hass, SOURCE, "rainy")
    await hass.async_block_till_done()

    assert hass.states.get("weather.bolzano").state == "rainy"
    assert mock_api.call_count == api_calls


async def test_pushes_forecast_on_source_change(
    hass: HomeAssistant, mock_api, hass_ws_client
) -> None:
    """Given a forecast card subscribed to weather.bolzano,
    When the source forecast changes and the source state changes,
    Then the card receives the new forecast."""
    _set_source(hass, SOURCE, "sunny")
    await _setup(hass, {CONF_FORECAST_ENTITY: SOURCE})

    forecast = [{"datetime": "2026-12-09T00:00:00+00:00", "condition": "sunny"}]

    async def get_forecasts(call: ServiceCall) -> dict:
        return {SOURCE: {"forecast": forecast}}

    # Replace the real service: the source is a bare state, not an entity.
    hass.services.async_register(
        "weather", "get_forecasts", get_forecasts, supports_response=SupportsResponse.ONLY
    )

    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {
            "type": "weather/subscribe_forecast",
            "entity_id": "weather.bolzano",
            "forecast_type": "daily",
        }
    )
    assert (await client.receive_json())["success"]
    first = await client.receive_json()
    assert first["event"]["forecast"][0]["condition"] == "sunny"

    forecast = [{"datetime": "2026-12-09T00:00:00+00:00", "condition": "rainy"}]
    _set_source(hass, SOURCE, "rainy")
    await hass.async_block_till_done()

    pushed = await client.receive_json()
    assert pushed["event"]["forecast"][0]["condition"] == "rainy"


async def test_follows_source_rename(hass: HomeAssistant, mock_api) -> None:
    """Given the source is in the entity registry,
    When it is renamed,
    Then the forecast_entity option holds the new ID
    And weather.bolzano follows the renamed source."""
    registry = er.async_get(hass)
    registry.async_get_or_create("weather", "test", "source", suggested_object_id="source")
    _set_source(hass, SOURCE, "sunny")
    entry = await _setup(hass, {CONF_FORECAST_ENTITY: SOURCE})

    registry.async_update_entity(SOURCE, new_entity_id="weather.renamed")
    await hass.async_block_till_done()
    # The source platform re-adds the state under the new ID.
    hass.states.async_remove(SOURCE)
    _set_source(hass, "weather.renamed", "rainy")
    await hass.async_block_till_done()

    assert entry.options[CONF_FORECAST_ENTITY] == "weather.renamed"
    state = hass.states.get("weather.bolzano")
    assert state.state == "rainy"
    assert state.attributes["forecast_source"] == "weather.renamed"


async def test_works_without_forecast_source(hass: HomeAssistant, mock_api) -> None:
    """Given no forecast_entity option,
    When the entry sets up,
    Then weather.bolzano has measurements, condition unknown and no features."""
    await _setup(hass)

    state = hass.states.get("weather.bolzano")
    assert state.state == "unknown"
    assert state.attributes["supported_features"] == 0
    assert float(state.attributes["temperature"]) == -1.4
