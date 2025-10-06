"""CSV data source for ingesting sales records from CSV files."""

import asyncio
import csv
from pathlib import Path

from pipeline.ingestion.base_source import BaseSource


class CSVSource(BaseSource):
    """Reads sales data from a CSV file."""

    def __init__(self, file_path: Path):
        super().__init__(name="csv_sales", source_type="csv")
        self.file_path = Path(file_path)

    def _read_csv(self) -> list[dict]:
        """Synchronously read the CSV file and return rows as dicts."""
        records: list[dict] = []
        with open(self.file_path, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                records.append(dict(row))
        return records

    async def fetch(self) -> list[dict]:
        """Read the CSV file in a thread executor and return wrapped records."""
        raw_rows = await asyncio.to_thread(self._read_csv)
        return [
            self.make_record(data=row, record_id=row.get("id"))
            for row in raw_rows
        ]
