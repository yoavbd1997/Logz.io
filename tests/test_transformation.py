# tests/test_sources.py
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from sources.weather_api import WeatherAPI
from sources.csv_file import CSVFileSource




# Fake API responses to mock requests.get
OPENWEATHERMAP_FAKE_RESPONSE = {
    "name": "Berlin",
    "main": {"temp": 18.5},
    "weather": [{"description": "Scattered clouds"}]
}

WEATHERAPI_FAKE_RESPONSE = {
    "location": {"name": "Berlin"},
    "current": {"temp_c": 18.5, "condition": {"text": "Scattered clouds"}}
}


class FakeResponse:
    def __init__(self, data):
        self._data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self._data


@pytest.mark.parametrize("provider,fake_data", [
    ("openweathermap", OPENWEATHERMAP_FAKE_RESPONSE),
    ("weatherapi", WEATHERAPI_FAKE_RESPONSE),
])
def test_weatherapi_transformation(monkeypatch, provider, fake_data):
    """
    Test the real WeatherAPI class transformation logic using mocked HTTP responses
    """
    # Patch requests.get to return our fake data
    import requests
    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: FakeResponse(fake_data))

    # Create source instance
    source = WeatherAPI(provider, "dummy_key", ["Berlin"])
    logs = list(source.fetch_data())  # this uses your real app's transformation

    # Expected unified format
    expected = [{
        "city": "Berlin",
        "temperature_celsius": 18.5,
        "description": "Scattered clouds",
        "source_provider": provider
    }]

    assert logs == expected
