"""Excel data source for ingesting financial reports from XLSX files."""

import asyncio
import csv
from pathlib import Path

from pipeline.ingestion.base_source import BaseSource


class ExcelSource(BaseSource):
    """Reads financial data from an Excel (.xlsx) file, with CSV fallback."""

    def __init__(self, file_path: Path, name: str = "excel_financial", source_type: str = "excel"):
        super().__init__(name=name, source_type=source_type)
        self.file_path = Path(file_path)

    def _read_excel(self) -> list[dict]:
        """Synchronously read the XLSX file and return rows as dicts.

        Falls back to reading a financial_reports.csv file in the same
        directory when openpyxl is not installed.
        """
        try:
            import openpyxl

            wb = openpyxl.load_workbook(self.file_path, read_only=True, data_only=True)
            ws = wb.active
            rows = list(ws.iter_rows(values_only=True))
            wb.close()

            if not rows:
                return []

            headers = [str(h) if h is not None else f"col_{i}" for i, h in enumerate(rows[0])]
            records: list[dict] = []
            for row in rows[1:]:
                record = {
                    headers[i]: cell for i, cell in enumerate(row)
                }
                records.append(record)
            return records
        except ImportError:
            pass

        # Fallback: read the CSV equivalent sitting alongside the xlsx path.
        csv_path = self.file_path.parent / "financial_reports.csv"
        records = []
        with open(csv_path, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                records.append(dict(row))
        return records

    async def fetch(self) -> list[dict]:
        """Read the Excel file in a thread executor and return wrapped records."""
        raw_rows = await asyncio.to_thread(self._read_excel)
        return [
            self.make_record(data=row, record_id=row.get("report_id"))
            for row in raw_rows
        ]
