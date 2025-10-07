"""MQTT data source for ingesting IoT events from a simulated MQTT broker."""

import asyncio
import json
from pathlib import Path

from pipeline.ingestion.base_source import BaseSource


class MQTTSource(BaseSource):
    """Simulates subscribing to an MQTT topic and receiving IoT device events.

    In production this would connect to a real MQTT broker and subscribe
    to topics.  For simulation purposes it reads messages from a JSON
    file and flattens the nested ``payload`` dict into top-level keys
    so that downstream processing sees a uniform flat schema.
    """

    #: Simulated delay (seconds) between receiving each MQTT message.
    MESSAGE_DELAY: float = 0.005

    def __init__(self, file_path: Path, name: str = "mqtt_iot_events", source_type: str = "mqtt"):
        super().__init__(name=name, source_type=source_type)
        self.file_path = Path(file_path)

    def _read_events(self) -> list[dict]:
        """Synchronously read the IoT events JSON file."""
        with open(self.file_path, encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, list):
            raise ValueError(
                f"Expected a JSON array in {self.file_path}, "
                f"got {type(data).__name__}"
            )
        return data

    @staticmethod
    def _flatten_payload(record: dict) -> dict:
        """Flatten the nested ``payload`` dict into top-level keys.

        Given a record like::

            {
                "event_id": "MQTT-000001",
                "device_id": "IOT-042",
                "payload": {"value": 23.5, "unit": "°C", "battery": 87.3},
                ...
            }

        Returns::

            {
                "event_id": "MQTT-000001",
                "device_id": "IOT-042",
                "payload_value": 23.5,
                "payload_unit": "°C",
                "payload_battery": 87.3,
                ...
            }
        """
        flat: dict = {}
        for key, value in record.items():
            if key == "payload" and isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    flat[f"payload_{sub_key}"] = sub_value
            else:
                flat[key] = value
        return flat

    async def fetch(self) -> list[dict]:
        """Simulate receiving IoT events from an MQTT subscription.

        Events are read from the backing file, each nested payload is
        flattened, and small async sleeps are inserted between messages
        to emulate real-time delivery from the broker.
        """
        raw_events = await asyncio.to_thread(self._read_events)

        records: list[dict] = []
        for event in raw_events:
            # Simulate broker delivery delay.
            await asyncio.sleep(self.MESSAGE_DELAY)
            flat_event = self._flatten_payload(event)
            records.append(
                self.make_record(data=flat_event, record_id=flat_event.get("event_id"))
            )
        return records
