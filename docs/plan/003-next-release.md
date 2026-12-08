# 003 — Next release

## Context

Diagnostics in the user's HA on 2026-12-09 (0.7.0) show `"wind_speed": 1.4400000000000002`.
`api.py` converts m/s to km/h with `* 3.6`, and the float result is not rounded.
The sensor state shows `1.44`, but the weather entity attributes and diagnostics carry the long value.

## Tasks

- [ ] **T01 — Round converted wind values.** Round `wind_speed` and `wind_gust` to 2 decimals after the m/s to km/h conversion in `api.py`.
  Done: unit test — Given `WG = 0.4` m/s, When the payload is parsed, Then `wind_speed` is `1.44`.
