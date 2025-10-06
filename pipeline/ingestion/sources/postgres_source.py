"""PostgreSQL data source simulated via a local SQLite database."""

from pathlib import Path

import aiosqlite

from pipeline.ingestion.base_source import BaseSource


class PostgresSource(BaseSource):
    """Simulates a PostgreSQL source by reading from a SQLite database file."""

    def __init__(self, db_path: Path):
        super().__init__(name="postgres_employees", source_type="postgresql")
        self.db_path = Path(db_path)

    async def fetch(self) -> list[dict]:
        """Query the employees table and return wrapped records."""
        records: list[dict] = []
        async with aiosqlite.connect(str(self.db_path)) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM employees") as cursor:
                columns = [description[0] for description in cursor.description]
                async for row in cursor:
                    data = dict(zip(columns, row))
                    records.append(
                        self.make_record(
                            data=data,
                            record_id=str(data.get("id")),
                        )
                    )
        return records
