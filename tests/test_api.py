"""Unit tests for the pure parsing functions."""

from datetime import datetime, timedelta, timezone

import pytest

from custom_components.meteo_alto_adige.api import (
    MeteoAltoAdigeError,
    Station,
    parse_sensor_data,
    parse_station_list,
    parse_timestamp,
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
    # MS, SF and WS stations are in; the PG water station is out.
    assert {s.station_id for s in stations} == {
        "83200MS",
        "23200MS",
        "45200SF",
        "82500WS",
    }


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


def test_parse_timestamp_cet() -> None:
    assert parse_timestamp("2026-12-08T22:30:00CET") == datetime(
        2026, 12, 8, 21, 30, tzinfo=timezone.utc
    )


def test_parse_timestamp_cest() -> None:
    parsed = parse_timestamp("2026-07-08T14:10:00CEST")
    assert parsed == datetime(2026, 7, 8, 12, 10, tzinfo=timezone.utc)
    assert parsed.utcoffset() == timedelta(hours=2)


@pytest.mark.parametrize(
    "value",
    [None, "", 42, "garbage", "2026-12-08T22:30:00", "2026-13-40T22:30:00CET",
     "2026-12-08T22:30:00+01:00CET", "2026-12-08T22:30:00UTC"],
)
def test_parse_timestamp_invalid(value) -> None:
    assert parse_timestamp(value) is None


def test_parse_sensor_data_picks_newest_parsed_timestamp() -> None:
    # As strings, "...23:30:00CEST" > "...22:50:00CET", but 23:30 CEST is 21:30 UTC.
    payload = [
        {"TYPE": "LT", "VALUE": 1.0, "DATE": "2026-10-25T23:30:00CEST"},
        {"TYPE": "LF", "VALUE": 80, "DATE": "2026-10-25T22:50:00CET"},
        {"TYPE": "WG", "VALUE": 1.0, "DATE": "garbage"},
        {"TYPE": "N", "VALUE": 0.0},
    ]
    data = parse_sensor_data(payload, Station(station_id="83200MS", name="Bolzano"))
    assert data["updated"] == datetime(2026, 10, 25, 21, 50, tzinfo=timezone.utc)


def test_parse_sensor_data_without_valid_dates() -> None:
    payload = [{"TYPE": "LT", "VALUE": 1.0, "DATE": "garbage"}]
    data = parse_sensor_data(payload, Station(station_id="83200MS", name="Bolzano"))
    assert data["updated"] is None


def test_parse_sensor_data_lists_reported_types() -> None:
    """Given a payload with an LT row and an empty LF row,
    Then both types count as reported and LF has no value."""
    payload = [
        {"TYPE": "LT", "VALUE": 1.0, "DATE": "2026-12-08T22:50:00CET"},
        {"TYPE": "LF", "VALUE": "", "DATE": "2026-12-08T22:50:00CET"},
    ]
    data = parse_sensor_data(payload, Station(station_id="83200MS", name="Bolzano"))
    assert data["sensor_types"] == frozenset({"LT", "LF"})
    assert data["humidity"] is None
    assert data["pressure"] is None
