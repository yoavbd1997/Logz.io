# sources/weather_api.py
import requests

class WeatherAPI:
    def __init__(self, name, api_key, cities):
        self.name = name.lower()  # ensure lowercase for provider checks
        self.api_key = api_key
        self.cities = cities or []
        self.provider = name

    def fetch_data(self):
        """
        Generator: fetch and transform weather data for all cities on the fly.
        Yields transformed log entries one by one.
        """
        for city in self.cities:
            try:
                if self.name == "openweathermap":
                    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={self.api_key}&units=metric"
                elif self.name == "weatherapi":
                    url = f"http://api.weatherapi.com/v1/current.json?key={self.api_key}&q={city}"
                else:
                    print(f"[WARNING] Unknown provider '{self.name}' for city '{city}'")
                    continue

                response = requests.get(url, timeout=10)
                response.raise_for_status()
                data = response.json()

                # Transform immediately and yield
                if self.name == "openweathermap":
                    city_name = data.get("name", "Unknown")
                    temp = data.get("main", {}).get("temp", 0.0)
                    desc = data.get("weather", [{}])[0].get("description", "No description")
                else:  # weatherapi
                    city_name = data.get("location", {}).get("name", "Unknown")
                    temp = data.get("current", {}).get("temp_c", 0.0)
                    desc = data.get("current", {}).get("condition", {}).get("text", "No description")

                yield {
                    "city": city_name,
                    "temperature_celsius": float(temp),
                    "description": desc,
                    "source_provider": self.provider
                }

            except requests.exceptions.Timeout:
                print(f"[ERROR] Timeout fetching data for {city} from {self.name}")
            except requests.exceptions.ConnectionError as e:
                print(f"[ERROR] Connection error fetching data for {city} from {self.name}: {e}")
            except requests.exceptions.HTTPError as e:
                print(f"[ERROR] HTTP error fetching data for {city} from {self.name}: {e} - Response: {getattr(e.response, 'text', '')}")
            except requests.exceptions.RequestException as e:
                print(f"[ERROR] Request exception fetching data for {city} from {self.name}: {e}")
            except Exception as e:
                print(f"[ERROR] Unexpected error fetching data for {city} from {self.name}: {e}")
