# 🌦 Logz.io Weather Poller

Collect weather data from OpenWeatherMap, WeatherAPI, and CSV files, transform it, and send to Logz.io.

## Setup

1. Install Python 3.10+  
2. Install libraries:

```bash
pip install asyncio requests pytest
Update config.json with your API keys, cities, and Logz.io token:

json
Copy code
{
  "poll_interval": 60,
  "logz": { "token": "YOUR_LOGZIO_TOKEN", "host": "listener-uk.logz.io" },
  "sources": [
    {"type": "weather_api", "name": "openweathermap", "api_key": "YOUR_KEY", "cities": ["Berlin"]},
    {"type": "csv_file", "name": "local_csv", "path": "./weather_data.csv"}
  ]
}
Run
bash
Copy code
python main.py
Logs will be printed and sent to Logz.io.

Test Transformation
bash
Copy code
pytest tests/test_sources.py -v
Checks the data transformation logic from APIs and CSV.

Libraries
asyncio, time → async polling

requests → API calls

csv → read CSV

pytest → unit tests

json → format logs

Made by Yoav Bar Din
