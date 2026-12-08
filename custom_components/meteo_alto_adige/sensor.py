from __future__ import annotations
from dataclasses import dataclass
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import DEGREE, PERCENTAGE, EntityCategory, UnitOfIrradiance, UnitOfLength, UnitOfPrecipitationDepth, UnitOfPressure, UnitOfSpeed, UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from .const import API_SENSOR_TYPES, DOMAIN
from .coordinator import MeteoAltoAdigeCoordinator
from .entity import MeteoAltoAdigeEntity

@dataclass(frozen=True, kw_only=True)
class Desc(SensorEntityDescription):
    data_key: str | None = None  # Coordinator data key, when it differs from key.
DESCRIPTIONS = (
 Desc(key="temperature", translation_key="temperature", device_class=SensorDeviceClass.TEMPERATURE, native_unit_of_measurement=UnitOfTemperature.CELSIUS, state_class=SensorStateClass.MEASUREMENT),
 Desc(key="humidity", translation_key="humidity", device_class=SensorDeviceClass.HUMIDITY, native_unit_of_measurement=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT),
 Desc(key="pressure", translation_key="pressure", device_class=SensorDeviceClass.ATMOSPHERIC_PRESSURE, native_unit_of_measurement=UnitOfPressure.HPA, state_class=SensorStateClass.MEASUREMENT),
 Desc(
     key="precipitation", 
     translation_key="precipitation", 
     device_class=SensorDeviceClass.PRECIPITATION, 
     native_unit_of_measurement=UnitOfPrecipitationDepth.MILLIMETERS, 
     state_class=SensorStateClass.MEASUREMENT),
 Desc(
     key="sunshine_duration",
     translation_key="sunshine_duration",
     device_class=SensorDeviceClass.DURATION,
     native_unit_of_measurement=UnitOfTime.SECONDS,
     state_class=SensorStateClass.MEASUREMENT,
 ),
 Desc(key="wind_speed", translation_key="wind_speed", device_class=SensorDeviceClass.WIND_SPEED, native_unit_of_measurement=UnitOfSpeed.KILOMETERS_PER_HOUR, state_class=SensorStateClass.MEASUREMENT),
 Desc(key="wind_gust", translation_key="wind_gust", device_class=SensorDeviceClass.WIND_SPEED, native_unit_of_measurement=UnitOfSpeed.KILOMETERS_PER_HOUR, state_class=SensorStateClass.MEASUREMENT),
 Desc(key="wind_bearing", translation_key="wind_bearing", device_class=SensorDeviceClass.WIND_DIRECTION, native_unit_of_measurement=DEGREE, state_class=SensorStateClass.MEASUREMENT_ANGLE),
 Desc(key="solar_radiation", translation_key="solar_radiation", device_class=SensorDeviceClass.IRRADIANCE, native_unit_of_measurement=UnitOfIrradiance.WATTS_PER_SQUARE_METER, state_class=SensorStateClass.MEASUREMENT),
 Desc(key="snow_height", translation_key="snow_height", device_class=SensorDeviceClass.DISTANCE, native_unit_of_measurement=UnitOfLength.CENTIMETERS, state_class=SensorStateClass.MEASUREMENT),
 Desc(key="last_measurement", translation_key="last_measurement", data_key="updated", device_class=SensorDeviceClass.TIMESTAMP, entity_category=EntityCategory.DIAGNOSTIC),
)
async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    """Create sensors for the types the station reports; remove the others (D2)."""
    coordinator = entry.runtime_data
    reported = coordinator.data["sensor_types"]
    registry = er.async_get(hass)
    created = []
    for d in DESCRIPTIONS:
        api_type = API_SENSOR_TYPES.get(d.data_key or d.key)
        if api_type is None or api_type in reported:
            created.append(d)
        elif entity_id := registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_{d.key}"):
            registry.async_remove(entity_id)
    async_add_entities([StationSensor(entry, coordinator, d) for d in created])
class StationSensor(MeteoAltoAdigeEntity, SensorEntity):
    """Representation of a station measurement."""

    def __init__(
        self,
        entry: ConfigEntry,
        coordinator: MeteoAltoAdigeCoordinator,
        description: Desc,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(entry, coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"

    @property
    def native_value(self):
        """Return the current sensor value."""
        description = self.entity_description
        return self.coordinator.data.get(description.data_key or description.key)
