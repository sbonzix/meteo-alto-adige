DOMAIN = "meteo_alto_adige"

CONF_STATION_ID = "station_id"
CONF_STATION_NAME = "station_name"
CONF_FORECAST_ENTITY = "forecast_entity"

API_BASE_URL = (
"https://geoservices.buergernetz.bz.it/"
        "services/meteo/v1"
)

STATIONS_URL = f"{API_BASE_URL}/stations"

SENSORS_URL = f"{API_BASE_URL}/sensors"

# Station code suffixes: MS weather, SF snow, WS wind. Water stations are excluded.
WEATHER_STATION_SUFFIXES = ("MS", "SF", "WS")

DEFAULT_SCAN_INTERVAL = 600

# Station entities become unavailable when the newest
# measurement is older than this.
STALE_AFTER_MINUTES = 60

# Coordinator data key -> API sensor TYPE it reads.
API_SENSOR_TYPES = {
    "temperature": "LT",
    "humidity": "LF",
    "pressure": "LD.RED",
    "precipitation": "N",
    "wind_speed": "WG",
    "wind_gust": "WG.BOE",
    "wind_bearing": "WR",
    "solar_radiation": "GS",
    "sunshine_duration": "SD",
    "snow_height": "HS",
}
