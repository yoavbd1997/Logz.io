# services/poller.py
import asyncio
import time
import json

class Poller:
    def __init__(self, sources, shipping_service, interval, batch_size=50):
        self.sources = sources
        self.shipping_service = shipping_service
        self.interval = interval
        self.batch_size = batch_size  # number of logs to send at once

    async def poll_source(self, source):
        """Poll a single source (supports generator-style fetch_data)."""
        try:
            loop = asyncio.get_running_loop()
            # Check if fetch_data is async generator
            if hasattr(source.fetch_data, "__aiter__"):
                async for log in source.fetch_data():
                    yield log
            else:
                # Run sync generator in executor
                for log in await loop.run_in_executor(None, lambda: list(source.fetch_data())):
                    yield log
        except Exception as e:
            print(f"[ERROR] Polling {getattr(source, 'provider', source)} failed: {e}")


    async def poll_all(self):
        """Async generator that polls all sources concurrently and yields logs as they arrive"""
        tasks = [self.poll_source(src) for src in self.sources]
        # Run each source concurrently
        pending = [asyncio.create_task(task.__anext__()) for task in tasks]
        task_map = {task: idx for idx, task in enumerate(pending)}
        while pending:
            done, _ = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
            for d in done:
                idx = task_map[d]
                task = tasks[idx]
                try:
                    log = d.result()
                    yield log
                    # Schedule next item from this source
                    next_task = asyncio.create_task(task.__anext__())
                    pending.append(next_task)
                    task_map[next_task] = idx
                except StopAsyncIteration:
                    # This source is exhausted
                    pass
                except Exception as e:
                    print(f"[ERROR] Source {getattr(self.sources[idx], 'provider', idx)} error: {e}")
            # Remove finished tasks
            pending = [t for t in pending if not t.done()]

    async def start_async(self):
        """Async loop: poll all sources and send batches periodically"""
        while True:
            cycle_start = time.time()
            print(f"[INFO] Starting new poll cycle at {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(cycle_start))}")
            batch = []
            async for log in self.poll_all():
                batch.append(log)
                if len(batch) >= self.batch_size:
                    await self.send_batch(batch)
                    batch = []
            if batch:
                await self.send_batch(batch)

            cycle_end = time.time()
            elapsed = cycle_end - cycle_start
            print(f"[INFO] Poll cycle finished. Duration: {elapsed:.2f} seconds")

            wait_time = max(0, self.interval - elapsed)
            print(f"[INFO] Waiting {wait_time:.2f} seconds until next cycle...\n")
            await asyncio.sleep(wait_time)


    async def send_batch(self, batch):
        """Send a batch of logs and print them"""
        try:
            print("[INFO] Logs to send:")
            print(json.dumps(batch, indent=2))
        except Exception as e:
            print(f"[ERROR] Failed to print batch: {e}")

        try:
            if hasattr(self.shipping_service, "send_batch_async"):
                await self.shipping_service.send_batch_async(batch)
            else:
                loop = asyncio.get_running_loop()
                await loop.run_in_executor(None, self.shipping_service.send_batch, batch)
            print(f"[INFO] Sent {len(batch)} logs to Logz.io")
        except Exception as e:
            print(f"[ERROR] Shipping batch failed: {e}")

    def start(self):
        print(f"[INFO] Async Poller started, polling every {self.interval} seconds...")
        asyncio.run(self.start_async())
