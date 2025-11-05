# services/shipping_service.py
import asyncio
import requests
import json
import time

class ShippingService:
    def __init__(self, logz_config, retries=3, backoff=1):
        """
        logz_config: dict with 'host' and 'token'
        retries: number of retry attempts on failure
        backoff: initial backoff in seconds (exponential backoff)
        """
        self.logz_config = logz_config
        self.retries = retries
        self.backoff = backoff

    def send_batch(self, data_batch):
        """
        Sends a batch of JSON logs to Logz.io using synchronous requests
        """
        url = f"https://{self.logz_config['host']}:8071/?token={self.logz_config['token']}"
        payload = "\n".join([json.dumps(d) for d in data_batch])
        headers = {"Content-Type": "application/json"}

        attempt = 0
        delay = self.backoff

        while attempt < self.retries:
            try:
                response = requests.post(url, headers=headers, data=payload, timeout=10)
                response.raise_for_status()
                print(f"[INFO] Successfully sent {len(data_batch)} logs to Logz.io (HTTP {response.status_code})")
                return response.status_code

            except requests.exceptions.Timeout:
                print(f"[WARNING] Timeout during shipping attempt {attempt+1}. Retrying in {delay}s...")
            except requests.exceptions.ConnectionError as e:
                print(f"[WARNING] Connection error during shipping attempt {attempt+1}: {e}. Retrying in {delay}s...")
            except requests.exceptions.HTTPError as e:
                status = getattr(e.response, "status_code", "Unknown")
                print(f"[ERROR] HTTP error {status}: {e}. Not retrying.")
                break  # HTTP errors like 400/401/403 usually won't succeed on retry
            except requests.exceptions.RequestException as e:
                print(f"[WARNING] Request exception during shipping attempt {attempt+1}: {e}. Retrying in {delay}s...")
            except Exception as e:
                print(f"[ERROR] Unexpected error during shipping attempt {attempt+1}: {e}. Retrying in {delay}s...")

            attempt += 1
            time.sleep(delay)
            delay *= 2  # exponential backoff

        print(f"[ERROR] Failed to send batch after {self.retries} attempts")
        return None

    async def send_batch_async(self, data_batch):
        """
        Optional async wrapper: runs send_batch in executor
        """
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, lambda: self.send_batch(data_batch))
