"""Unit tests for the pure parsing functions."""

import pytest

from custom_components.meteo_alto_adige.api import (
    MeteoAltoAdigeError,
    Station,
    parse_sensor_data,
    parse_station_list,
)

from .conftest import load_fixture_json


def test_parse_station_list_filters_and_uses_italian_name() -> None:
    payload = {
        "features": [
            {"properties": {"SCODE": "83200MS", "NAME_I": "Bolzano", "NAME_D": "Bozen"}},
            {"properties": {"SCODE": "99999XX", "NAME_I": "Not a weather station"}},
        ]
    }
    stations = parse_station_list(payload)
    assert [(s.station_id, s.name) for s in stations] == [("83200MS", "Bolzano")]


def test_parse_station_list_fixture() -> None:
    stations = parse_station_list(load_fixture_json("stations.json"))
    assert {s.station_id for s in stations} == {"83200MS", "23200MS"}
    assert all(s.station_id.endswith("MS") for s in stations)


def test_parse_station_list_invalid() -> None:
    with pytest.raises(MeteoAltoAdigeError):
        parse_station_list({})


def test_parse_sensor_data_converts_wind_to_kmh() -> None:
    payload = [
        {"TYPE": "WG", "VALUE": 10.0, "DATE": "2026-12-08T22:50:00CET"},
        {"TYPE": "WG.BOE", "VALUE": 5.0, "DATE": "2026-12-08T22:50:00CET"},
        {"TYPE": "LT", "VALUE": -1.4, "DATE": "2026-12-08T22:50:00CET"},
    ]
    data = parse_sensor_data(payload, Station(station_id="83200MS", name="Bolzano"))
    assert data["wind_speed"] == pytest.approx(36.0)
    assert data["wind_gust"] == pytest.approx(18.0)
    assert data["temperature"] == -1.4
    assert data["humidity"] is None
