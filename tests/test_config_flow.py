"""Config flow scenarios."""

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.meteo_alto_adige.const import DOMAIN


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
