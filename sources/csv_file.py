# sources/csv_file.py
import csv
import os

class CSVFileSource:
    def __init__(self, path):
        self.path = path
        self.provider = "file"

    def fetch_data(self):
        """
        Generator: Reads the CSV file and yields each row as a transformed log.
        """
        if not os.path.exists(self.path):
            print(f"[ERROR] CSV file '{self.path}' not found.")
            return  # generator exits immediately

        try:
            with open(self.path, newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    try:
                        city = row.get("city", "Unknown")
                        temp = float(row.get("temperature", 0.0))
                        desc = row.get("description", "No description")
                        yield {
                            "city": city,
                            "temperature_celsius": temp,
                            "description": desc,
                            "source_provider": self.provider
                        }
                    except ValueError as e:
                        print(f"[WARNING] Skipping row due to invalid temperature: {row} ({e})")
                    except Exception as e:
                        print(f"[WARNING] Skipping row due to unexpected error: {row} ({e})")
        except FileNotFoundError:
            print(f"[ERROR] CSV file '{self.path}' not found.")
        except csv.Error as e:
            print(f"[ERROR] CSV parsing error in '{self.path}': {e}")
        except Exception as e:
            print(f"[ERROR] Unexpected error reading CSV '{self.path}': {e}")
