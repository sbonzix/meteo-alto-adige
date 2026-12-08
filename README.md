# Meteo Alto Adige Stations

Custom integration for Home Assistant providing current measurements
from the official weather stations of the Autonomous Province of
Bolzano - South Tyrol.

## Features
- Official South Tyrol Open Data weather service
- Dynamic selection of official weather stations
- Air temperature
- Relative humidity
- Atmospheric pressure
- Precipitation
- Wind speed
- Wind gust
- Wind direction in degrees
- Global solar radiation
- Sunshine duration
- Time of the last measurement
- Optional external Home Assistant weather entity for conditions
  and forecasts
- Daily, hourly and twice-daily forecasts when supported
- Italian, German and English translations
- UI-based configuration

## Data sources

Observed measurements and station metadata are provided by the
Civil Protection Agency of the Autonomous Province of
Bolzano - South Tyrol.

Weather condition and forecast data are obtained from an existing
MeteoEuregio weather entity in Home Assistant.

Full attribution in Italian, German and English is available in
NOTICE.md.

## Weather conditions and forecasts

Current measurements are obtained directly from the official
South Tyrol Open Data weather services.

Optionally, any Home Assistant `weather` entity can be selected
to provide the current weather condition and forecasts.

The forecast provider is optional. Without one, all current
measurements from the selected provincial weather station remain
available.

The forecast source can be configured or changed from:

Settings > Devices & services > Meteo Alto Adige Stations > Configure

## Observations and forecast source

The measurements always come from the selected provincial station.
The forecast source only supplies the condition and the forecasts.

Other weather integrations also report their own observations,
often from a different station. Example: MeteoEuregio picks the
station nearest to its configured coordinates and ignores altitude.
In Bolzano it can pick Jenesien (973 m) instead of Bolzano (245 m).
On winter nights, the two can differ by more than 7 °C.

To show one outdoor temperature in the Overview:

1. Set the forecast integration to the coordinates of your station.
   The station coordinates are attributes of this weather entity.
2. Hide the forecast weather entity:
   Settings > Entities > the entity > Settings > Visible.
   It still works as the forecast source.

If the forecast entity is renamed, this integration follows the new
entity ID. If it is deleted and added again, select it again under
Configure.

## Data age

Each station sends new data every 10 minutes. When the newest
measurement is older than 60 minutes, all entities of the station
become unavailable. The **Last measurement** diagnostic sensor shows
the time of the newest measurement.

## Installation

### Marketplace (Home Assistant 2026.11 or later)

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=sbonzix&repository=meteo-alto-adige&category=integration)

1. Select the button above, then select **Download**.
2. Restart Home Assistant.
3. Add the integration:

[![Open your Home Assistant instance and start setting up Meteo Alto Adige Stations.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=meteo_alto_adige)

### HACS (Home Assistant before 2026.11)

[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=sbonzix&repository=meteo-alto-adige&category=integration)

Download the integration, restart Home Assistant, then add it with
the second button above.

### Manual installation

Copy:

    custom_components/meteo_alto_adige

into the `custom_components` directory of Home Assistant.

Restart Home Assistant, then open:

    Settings > Devices & services > Add integration

Search for:

    Meteo Alto Adige Stations

## Disclaimer

This is an independent open-source project. It is not an official
integration of, endorsed by, or affiliated with the Autonomous
Province of Bolzano - South Tyrol, its Civil Protection Agency,
SIAG, Meteo Alto Adige, or MeteoEuregio.

## License

The integration source code is released under the MIT License.

See NOTICE.md for data sources, licensing and attribution.
