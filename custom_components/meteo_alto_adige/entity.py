"""Shared base entity for Meteo Alto Adige."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_STATION_ID, CONF_STATION_NAME, DOMAIN
from .coordinator import MeteoAltoAdigeCoordinator

ATTRIBUTION = (
    "IT: Dati delle stazioni meteorologiche: "
    "Agenzia per la Protezione civile, "
    "Provincia autonoma di Bolzano - Alto Adige. | "
    "DE: Wetterstationsdaten: Agentur für Bevölkerungsschutz, "
    "Autonome Provinz Bozen - Südtirol. | "
    "EN: Weather-station data: Civil Protection Agency, "
    "Autonomous Province of Bolzano - South Tyrol."
)


class MeteoAltoAdigeEntity(CoordinatorEntity[MeteoAltoAdigeCoordinator]):
    """Base entity: one device per station, shared attribution."""

    _attr_has_entity_name = True
    _attr_attribution = ATTRIBUTION

    def __init__(
        self, entry: ConfigEntry, coordinator: MeteoAltoAdigeCoordinator
    ) -> None:
        """Initialize the device info from the config entry."""
        super().__init__(coordinator)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.data[CONF_STATION_ID])},
            name=entry.data[CONF_STATION_NAME],
            manufacturer="Provincia autonoma di Bolzano",
        )
