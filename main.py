# main.py
from services.config_service import ConfigService
from services.shipping_service import ShippingService
from services.poller import Poller
from sources.weather_api import WeatherAPI
from sources.csv_file import CSVFileSource

SOURCE_CLASSES = {
    "weather_api": WeatherAPI,
    "csv_file": CSVFileSource,
}

def main():
    try:
        # Load configuration
        config_service = ConfigService()
        logz_config = config_service.get_logz_config()
        sources_config = config_service.get_sources_config()
        poll_interval = config_service.get_poll_interval()
    except Exception as e:
        print(f"[ERROR] Failed to load configuration: {e}")
        return

    # Validate Logz.io config
    if not logz_config.get("host") or not logz_config.get("token"):
        print("[ERROR] Logz.io host or token is missing in config.")
        return

    # Instantiate sources
    sources = []
    for s in sources_config:
        try:
            cls = SOURCE_CLASSES.get(s.get("type"))
            if not cls:
                print(f"[WARNING] Unknown source type: {s.get('type')}")
                continue

            if s["type"] == "weather_api":
                api_key = s.get("api_key")
                name = s.get("name")
                cities = s.get("cities", [])
                if not api_key or not name:
                    print(f"[WARNING] Missing name or api_key for source: {s}")
                    continue
                sources.append(cls(name, api_key, cities))

            elif s["type"] == "csv_file":
                path = s.get("path")
                if not path:
                    print(f"[WARNING] Missing path for CSV source: {s}")
                    continue
                sources.append(cls(path))

        except Exception as e:
            print(f"[ERROR] Failed to initialize source {s}: {e}")

    if not sources:
        print("[ERROR] No valid sources configured. Exiting.")
        return

    # Initialize shipping service
    try:
        shipping_service = ShippingService(logz_config)
    except Exception as e:
        print(f"[ERROR] Failed to initialize shipping service: {e}")
        return

    # Start the Poller
    try:
        poller = Poller(sources, shipping_service, poll_interval)
        poller.start()
    except Exception as e:
        print(f"[ERROR] Poller failed to start: {e}")

if __name__ == "__main__":
    main()






# project/
# │
# ├─ main.py                 # Orchestrates everything
# ├─ config.json             # Configuration for sources, interval, Logz.io
# │
# ├─ sources/                # All source implementations
# │   ├─ __init__.py
# │   ├─ weather_api.py      # OpenWeatherMap & WeatherAPI.com
# │   └─ csv_file.py         # Local CSV source
# │
# ├─ services/               # Core services
# │   ├─ __init__.py
# │   ├─ config_service.py   # Loads JSON config
# │   ├─ shipping_service.py # Sends logs to Logz.io
# │   └─ poller.py           # Polls all sources and sends logs
# │
# └─ weather_data.csv        # Example CSV file (if needed locally)
