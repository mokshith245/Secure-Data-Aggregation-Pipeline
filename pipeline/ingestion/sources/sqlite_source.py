"""SQLite data source for ingesting server log records."""

from pathlib import Path

import aiosqlite

from pipeline.ingestion.base_source import BaseSource


class SQLiteSource(BaseSource):
    """Reads server log data from a SQLite database."""

    def __init__(self, db_path: Path):
        super().__init__(name="sqlite_logs", source_type="sqlite")
        self.db_path = Path(db_path)

    async def fetch(self) -> list[dict]:
        """Query the server_logs table and return wrapped records."""
        records: list[dict] = []
        async with aiosqlite.connect(str(self.db_path)) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM server_logs") as cursor:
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
