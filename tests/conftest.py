"""Shared fixtures."""

import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Allow loading the custom integration."""
    yield


# Five minutes after the newest fixture measurement (2026-12-08T22:50:00CET).
FROZEN_NOW = "2026-12-08T21:55:00+00:00"


@pytest.fixture(autouse=True)
def frozen_clock(freezer):
    """Freeze the clock so the fixture data is fresh."""
    freezer.move_to(FROZEN_NOW)
    return freezer


def load_fixture_json(name: str):
    """Load a recorded API response."""
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture
def mock_api(aioclient_mock):
    """Mock both API endpoints with recorded responses."""
    from custom_components.meteo_alto_adige.const import SENSORS_URL, STATIONS_URL

    aioclient_mock.get(STATIONS_URL, json=load_fixture_json("stations.json"))
    aioclient_mock.get(SENSORS_URL, json=load_fixture_json("sensors_83200MS.json"))
    return aioclient_mock
