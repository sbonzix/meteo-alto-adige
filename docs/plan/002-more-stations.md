# 002 — More stations, snow height, only reported sensors

## Context

Live API count on 2026-12-09 (one `sensors` request, all stations):

| Station kind | Count | Supported today | Measurements |
|---|---|---|---|
| `MS` weather | 61 | yes | LT, LF, N, LD.RED, GS, SD, wind; HS at 3 |
| `SF` snow / high mountain | 23 | no | HS, LT, LF, N, wind |
| `WS` wind | 14 | no | LT, LF, wind |
| `PG`, `SE`, `GW` water | 133 | no (out of scope) | Q, W, WT, W.ABST, SSTF |

- `api.py:111` keeps only codes that end in `MS`.
- `sensor.py:38` creates all sensor descriptions for every station. 12 `MS` stations have no wind and 8 have no radiation or sunshine, so those sensors stay `unknown`.
- Snow height (HS, cm) exists at 26 stations, but no sensor reads it.

Out of scope: water stations and water temperature (WT). They belong to a hydrology integration.

## Tasks

- [x] **T01 — Support `SF` and `WS` stations.** Accept codes that end in `MS`, `SF` or `WS`. Show the altitude in the station dropdown, e.g. "Passo di Costalunga (1715 m)" (decision D1).
  Done: scenario — Given the station list fixture, When the user opens the config flow, Then `SF` and `WS` stations are listed with their altitude, and water stations are not.
- [x] **T02 — Snow height sensor.** Add `snow_height` from `HS`: device class `DISTANCE`, unit cm, state class `MEASUREMENT`. Translations in en, it, de.
  Done: scenario — Given a recorded `SF` station payload, When the entry sets up, Then the snow height sensor shows the fixture value in cm.
- [x] **T03 — Create only reported sensors.** At setup, create a sensor only when its type is in the station payload. Keep the weather entity for every station. Handle existing entities of types the station never reports (decision D2).
  Done: scenario — Given a recorded `WS` station payload without pressure, When the entry sets up, Then no pressure sensor exists and the temperature sensor has its value. Existing unique IDs do not change.
- [x] **T04 — Release 0.7.0.** Bump the version, merge after CI is green, create a full GitHub release. It also ships diagnostics from plan 001.
  Done: the user's HA shows 0.7.0 installed, and `weather.esterno_bolzano` and its sensors keep their entity IDs and history.

## Decisions

- D1 (decided): show the altitude in the station dropdown. Existing entry titles stay.
- D2 (decided): at setup, remove registry entries for sensor types the station does not report. A type that comes back later is created again with the same unique ID.
  Risk: if the API leaves out a type for one request at startup, that entity is removed, and its user settings (name, area) are lost. The unique ID and normally the entity ID come back.

## Green

`.venv/bin/python -m pytest -q` + Hassfest + HACS validation in CI.
