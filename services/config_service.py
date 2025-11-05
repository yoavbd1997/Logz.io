# services/config_service.py
import json
import os

class ConfigService:
    def __init__(self, path="config.json"):
        self.path = path
        self.config = {}

        if not os.path.exists(self.path):
            print(f"[WARNING] Config file '{self.path}' not found. Using empty config.")
            return

        try:
            with open(self.path, "r", encoding="utf-8") as f:
                self.config = json.load(f)
        except json.JSONDecodeError as e:
            print(f"[ERROR] Failed to parse JSON in '{self.path}': {e}")
            self.config = {}
        except Exception as e:
            print(f"[ERROR] Unexpected error reading config file '{self.path}': {e}")
            self.config = {}

    def get_poll_interval(self):
        """Return default polling interval in seconds."""
        try:
            interval = self.config.get("poll_interval", 60)
            if not isinstance(interval, int) or interval <= 0:
                print(f"[WARNING] Invalid poll_interval '{interval}' in config. Using default 60s.")
                return 60
            return interval
        except Exception as e:
            print(f"[ERROR] Error getting poll_interval: {e}")
            return 60

    def get_sources_config(self):
        """Return the list of sources from config."""
        try:
            sources = self.config.get("sources", [])
            if not isinstance(sources, list):
                print(f"[WARNING] 'sources' is not a list in config. Using empty list.")
                return []
            return sources
        except Exception as e:
            print(f"[ERROR] Error getting sources config: {e}")
            return []

    def get_logz_config(self):
        """Return Logz.io credentials."""
        try:
            logz = self.config.get("logz", {})
            if not isinstance(logz, dict):
                print(f"[WARNING] 'logz' section is invalid in config. Using empty dict.")
                return {}
            return logz
        except Exception as e:
            print(f"[ERROR] Error getting Logz.io config: {e}")
            return {}
