"""WebSocket data source for ingesting trade data from a simulated WebSocket stream."""

import asyncio
import json
from pathlib import Path

from pipeline.ingestion.base_source import BaseSource


class WebSocketSource(BaseSource):
    """Simulates a WebSocket connection that streams trade messages.

    In production this would connect to a real WebSocket endpoint.  For
    simulation purposes it reads messages from a JSON file and introduces
    small delays between them to mimic network latency.
    """

    #: Simulated delay (seconds) between receiving each "message".
    MESSAGE_DELAY: float = 0.01

    def __init__(self, file_path: Path, name: str = "websocket_trades", source_type: str = "websocket"):
        super().__init__(name=name, source_type=source_type)
        self.file_path = Path(file_path)

    def _read_trades(self) -> list[dict]:
        """Synchronously read the trade messages JSON file."""
        with open(self.file_path, encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, list):
            raise ValueError(
                f"Expected a JSON array in {self.file_path}, "
                f"got {type(data).__name__}"
            )
        return data

    async def fetch(self) -> list[dict]:
        """Simulate receiving trade messages over a WebSocket connection.

        Each message is read from the backing file and a small async sleep
        is inserted between messages to emulate real-time streaming.
        """
        raw_messages = await asyncio.to_thread(self._read_trades)

        records: list[dict] = []
        for msg in raw_messages:
            # Simulate network latency between messages.
            await asyncio.sleep(self.MESSAGE_DELAY)
            records.append(
                self.make_record(data=msg, record_id=msg.get("trade_id"))
            )
        return records
