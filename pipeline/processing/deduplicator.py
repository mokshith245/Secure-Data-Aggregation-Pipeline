"""Hash-based deduplication for ingested records."""


class Deduplicator:
    """Removes duplicate records based on data hash."""

    def __init__(self):
        self._seen_hashes: set[str] = set()

    def deduplicate(self, records: list[dict]) -> tuple[list[dict], int]:
        """Remove duplicates from a batch. Returns (unique_records, duplicates_removed)."""
        unique = []
        duplicates = 0

        for record in records:
            data_hash = record.get("data_hash", "")
            if data_hash and data_hash not in self._seen_hashes:
                self._seen_hashes.add(data_hash)
                unique.append(record)
            else:
                duplicates += 1

        return unique, duplicates

    @property
    def total_seen(self) -> int:
        return len(self._seen_hashes)

    def reset(self):
        """Clear the seen hashes set."""
        self._seen_hashes.clear()
