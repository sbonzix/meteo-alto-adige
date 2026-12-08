# 001 — Reliability and quality

## Context

The Overview dashboard shows two temperatures for "Bolzano". Diagnosis (2026-12-08, 22:45):

| Entity | Temperature | Source |
|---|---|---|
| `weather.esterno_bolzano` (this integration) | -1.0 °C | Station 83200MS Bolzano, 245 m |
| `weather.esterno_meteoeuregio` (MeteoEuregio) | 6.7 °C | Station Jenesien, 973 m |

- Both weather entities are in the area "Esterno". The generated Overview shows both.
- The raw API returns `LT = -1.0` for 83200MS at 22:30 CET. This integration reports the correct value.
- The 7.7 °C gap is a night temperature inversion: the valley floor is colder than Jenesien.
- MeteoEuregio is configured as the forecast source. Its current conditions come from a different station.

Conclusion: no data bug. The confusion comes from two observation entities for different places.

## Defects found in the code

1. `weather.py`: forecast subscribers refresh only on coordinator updates. A source forecast change does not reach the forecast card.
2. `weather.py`: `condition` and `supported_features` read the source state, but no listener writes the state when the source changes.
3. `api.py`: `updated` is a raw string (`2026-12-08T22:30:00CET`). No stale-data check exists.
4. `sensor.py`: `sunshine_duration` has no `DURATION` device class. `solar_radiation` has no `IRRADIANCE` device class. Wind bearing has no sensor.
5. `sensor.py` and `weather.py` duplicate `device_info`. `sensor.py` hard-codes the domain string.
6. The repository has no tests. CI runs only Hassfest and HACS validation.

## Tasks

Now:

- [x] **T01 — Test harness.** Add `pytest-homeassistant-custom-component`, recorded API fixtures, and a CI test job.
  Done: `pytest` passes locally and in CI with one smoke test (config entry sets up, entities exist).
- [x] **T02 — Parse the timestamp.** Convert `DATE` (`CET`/`CEST` suffix) to an aware datetime. Add a `last_measurement` timestamp sensor.
  Done: unit tests for CET and CEST pass. The sensor shows the measurement time in the UI.
- [x] **T03 — Stale data.** Mark the station entities unavailable when the newest measurement is older than 60 minutes (decision D1).
  Done: scenario — Given a fixture 2 h old, When the coordinator refreshes, Then the temperature sensor is `unavailable`.
- [x] **T04 — Follow the forecast source.** Track state changes of the source entity. Write the state and call `async_update_listeners` on change.
  Follow entity registry renames of the source and update the stored option. Seen on 2026-12-08: the source was re-added as `weather.esterno_bolzano_2`, and the condition stayed `unknown` until a manual reload.
  Done: scenario — Given a forecast card on `weather.esterno_bolzano`, When the source forecast changes or the source is renamed, Then the card and the condition update without a reload.
- [x] **T05 — Sensor metadata.** Add `DURATION` and `IRRADIANCE` device classes and a wind-bearing sensor. Move `device_info` to one shared base entity.
  Done: the existing entity IDs keep their unique IDs. The sensors show correct icons and units in the UI.

Later:

- [x] **T06 — README.** Explain observation vs. forecast source. Show how to keep one outdoor temperature in the Overview.
  Replace the install section: a "My Home Assistant" button for the Marketplace repository (`marketplace_repository`, HA 2026.11+; `hacs_repository` for older HA), a `config_flow_start` button for `meteo_alto_adige`, then manual install.
  Done: both buttons open the right page in a real HA instance.
- [x] **T08 — Release 0.6.0.** Bump `manifest.json` version. Merge after CI (tests, Hassfest, HACS) is green. Create a full GitHub release, not only a tag.
  Done: the Marketplace shows 0.6.0 as an update in the user's HA.
- [x] **T09 — Repository metadata (GitHub UI, owner).** Description, topics (`home-assistant`, `hacs`, `integration`, `weather`, `south-tyrol`), issues enabled.
  Done: the repository page shows the description and topics.
- [x] **T10 — Default catalog PR (owner).** Fork `hacs/default`, add `sbonzix/meteo-alto-adige` to the `integration` file in alphabetical order, fill in the full PR template. Review takes months.
  Done: the PR is open and its checks pass. Already done: hacs/default PR #13292 merged on 2026-11-04.
- [ ] **T07 — Diagnostics.** Add `diagnostics.py` with the raw station payload for bug reports.

## Green

`pytest` (T01 defines it) + Hassfest + HACS validation.
