"""Abstract base class for all data sources."""

import hashlib
import json
from abc import ABC, abstractmethod
from datetime import datetime


class BaseSource(ABC):
    """Abstract base class that all data source implementations must extend."""

    def __init__(self, name: str, source_type: str):
        self.name = name
        self.source_type = source_type

    @abstractmethod
    async def fetch(self) -> list[dict]:
        """Fetch raw data from the source. Returns a list of record dicts."""
        ...

    @staticmethod
    def compute_hash(record: dict) -> str:
        """Compute a SHA-256 hash of a record for deduplication."""
        serialized = json.dumps(record, sort_keys=True, default=str)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    def make_record(self, data: dict, record_id: str | None = None) -> dict:
        """Wrap raw data with source metadata."""
        return {
            "source_name": self.name,
            "source_type": self.source_type,
            "record_id": record_id,
            "data": data,
            "data_hash": self.compute_hash(data),
            "ingested_at": datetime.utcnow().isoformat(),
        }
