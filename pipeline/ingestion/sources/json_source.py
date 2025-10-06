"""JSON data source for ingesting inventory records from JSON files."""

import asyncio
import json
from pathlib import Path

from pipeline.ingestion.base_source import BaseSource


class JSONSource(BaseSource):
    """Reads inventory data from a JSON array file."""

    def __init__(self, file_path: Path):
        super().__init__(name="json_inventory", source_type="json")
        self.file_path = Path(file_path)

    def _read_json(self) -> list[dict]:
        """Synchronously read the JSON file and return the parsed array."""
        with open(self.file_path, encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, list):
            raise ValueError(
                f"Expected a JSON array in {self.file_path}, "
                f"got {type(data).__name__}"
            )
        return data

    async def fetch(self) -> list[dict]:
        """Read the JSON file in a thread executor and return wrapped records."""
        raw_items = await asyncio.to_thread(self._read_json)
        return [
            self.make_record(data=item, record_id=item.get("id"))
            for item in raw_items
        ]
