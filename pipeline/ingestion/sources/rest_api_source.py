"""REST API data source that simulates fetching weather data from an API."""

import asyncio
import json
from pathlib import Path

from pipeline.ingestion.base_source import BaseSource


class RESTAPISource(BaseSource):
    """Simulates a REST API call by reading from a local JSON file."""

    def __init__(self, file_path: Path):
        super().__init__(name="rest_api_weather", source_type="rest_api")
        self.file_path = Path(file_path)

    def _read_json(self) -> list[dict]:
        """Synchronously read the simulated API response JSON file."""
        with open(self.file_path, encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, list):
            raise ValueError(
                f"Expected a JSON array in {self.file_path}, "
                f"got {type(data).__name__}"
            )
        return data

    async def fetch(self) -> list[dict]:
        """Simulate an API call with a small delay, then return wrapped records."""
        # Simulate network latency
        await asyncio.sleep(0.1)

        raw_items = await asyncio.to_thread(self._read_json)
        return [
            self.make_record(data=item, record_id=item.get("id"))
            for item in raw_items
        ]
