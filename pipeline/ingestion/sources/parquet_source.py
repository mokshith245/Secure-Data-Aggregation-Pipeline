"""Parquet data source for ingesting sensor readings from Parquet files."""

import asyncio
import json
from pathlib import Path

from pipeline.ingestion.base_source import BaseSource


class ParquetSource(BaseSource):
    """Reads sensor data from a Parquet file, with JSON fallback."""

    def __init__(self, file_path: Path, name: str = "parquet_sensors", source_type: str = "parquet"):
        super().__init__(name=name, source_type=source_type)
        self.file_path = Path(file_path)

    def _read_parquet(self) -> list[dict]:
        """Synchronously read the Parquet file and return rows as dicts.

        Falls back to reading a sensor_readings.json file in the same
        directory when pyarrow is not installed.
        """
        try:
            import pyarrow.parquet as pq

            table = pq.read_table(self.file_path)
            col_dict = table.to_pydict()
            return self._columns_to_rows(col_dict)
        except ImportError:
            pass

        # Fallback: read the JSON equivalent sitting alongside the parquet path.
        json_path = self.file_path.parent / "sensor_readings.json"
        with open(json_path, encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, list):
            raise ValueError(
                f"Expected a JSON array in {json_path}, got {type(data).__name__}"
            )
        return data

    @staticmethod
    def _columns_to_rows(col_dict: dict) -> list[dict]:
        """Convert a column-oriented dict (from pyarrow) to a list of row dicts."""
        keys = list(col_dict.keys())
        if not keys:
            return []
        n_rows = len(col_dict[keys[0]])
        return [
            {key: col_dict[key][i] for key in keys}
            for i in range(n_rows)
        ]

    async def fetch(self) -> list[dict]:
        """Read the Parquet file in a thread executor and return wrapped records."""
        raw_rows = await asyncio.to_thread(self._read_parquet)
        return [
            self.make_record(data=row, record_id=row.get("sensor_id"))
            for row in raw_rows
        ]
