"""Config flow scenarios."""

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.meteo_alto_adige.const import DOMAIN, SENSORS_URL, STATIONS_URL

from .conftest import load_fixture_json


async def _submit(hass: HomeAssistant):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    return await hass.config_entries.flow.async_configure(
        result["flow_id"], {"station_id": "83200MS"}
    )


async def test_user_flow_creates_entry_then_rejects_duplicate(
    hass: HomeAssistant, mock_api
) -> None:
    result = await _submit(hass)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Bolzano"
    assert result["data"] == {"station_id": "83200MS", "station_name": "Bolzano"}
    await hass.async_block_till_done()

    result = await _submit(hass)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_station_options_show_altitude_and_skip_water(
    hass: HomeAssistant, mock_api
) -> None:
    """Given the station list fixture, When the user opens the flow,
    Then SF and WS stations show their altitude and no water station is listed."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    selector = result["data_schema"].schema["station_id"]
    options = {o["value"]: o["label"] for o in selector.config["options"]}
    assert options["45200SF"] == "Casies Malga Pfinn (2152 m)"
    assert options["82500WS"] == "Corno del Renon (2260 m)"
    assert options["83200MS"] == "Bolzano (245 m)"
    assert "89940PG" not in options


async def test_user_flow_creates_snow_station_entry(
    hass: HomeAssistant, mock_api
) -> None:
    """Given an SF station, When the user selects it,
    Then the entry uses the plain station name."""
    mock_api.clear_requests()
    mock_api.get(STATIONS_URL, json=load_fixture_json("stations.json"))
    mock_api.get(SENSORS_URL, json=load_fixture_json("sensors_45200SF.json"))
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"station_id": "45200SF"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Casies Malga Pfinn"
    assert result["data"]["station_id"] == "45200SF"
