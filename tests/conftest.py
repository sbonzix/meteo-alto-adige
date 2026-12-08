"""Shared fixtures."""

import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Allow loading the custom integration."""
    yield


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
