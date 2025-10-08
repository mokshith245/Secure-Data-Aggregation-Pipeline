"""Data cleaning, normalization, and type coercion for ingested records."""

import re
from datetime import datetime


class DataTransformer:
    """Cleans and normalizes ingested data records."""

    # Fields that should be cast to float
    FLOAT_FIELDS = {
        "unit_price", "total_amount", "unit_cost", "salary", "performance_score",
        "response_time_ms", "temperature_c", "pressure_kpa", "vibration_mm_s",
        "revenue", "expenses", "profit", "price", "total_spent", "impact_score",
        "payload_value", "humidity_pct", "wind_speed_kmh", "pressure_hpa",
        "budget_allocated", "budget_used_pct", "battery_pct", "battery",
    }

    # Fields that should be cast to int
    INT_FIELDS = {
        "quantity", "stock_quantity", "reorder_level", "status_code",
        "volume", "login_count", "headcount", "qos",
    }

    # Fields that should be lowercase strings
    LOWERCASE_FIELDS = {
        "category", "region", "payment_method", "condition", "status",
        "level", "side", "exchange", "account_type", "device_type",
        "sentiment", "country", "currency", "type",
    }

    DATE_PATTERNS = [
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
        "%a, %d %b %Y %H:%M:%S %z",
        "%a, %d %b %Y %H:%M:%S +0000",
    ]

    def transform_batch(self, records: list[dict]) -> list[dict]:
        """Transform a batch of records."""
        return [self._transform_record(r) for r in records]

    def _transform_record(self, record: dict) -> dict:
        """Apply all transformations to a single record."""
        data = record.get("data", {})
        cleaned = {}
        for key, value in data.items():
            clean_key = self._normalize_key(key)
            clean_value = self._coerce_value(clean_key, value)
            clean_value = self._clean_string(clean_key, clean_value)
            cleaned[clean_key] = clean_value

        record["data"] = cleaned
        return record

    def _normalize_key(self, key: str) -> str:
        """Normalize field names to snake_case."""
        key = key.strip().lower()
        key = re.sub(r"[^\w\s]", "_", key)
        key = re.sub(r"\s+", "_", key)
        key = re.sub(r"_+", "_", key)
        return key.strip("_")

    def _coerce_value(self, key: str, value) -> any:
        """Coerce values to appropriate types."""
        if value is None or value == "":
            return None

        if key in self.FLOAT_FIELDS:
            try:
                return round(float(value), 4)
            except (ValueError, TypeError):
                return value

        if key in self.INT_FIELDS:
            try:
                return int(float(value))
            except (ValueError, TypeError):
                return value

        # Try to parse date-like strings
        if isinstance(value, str) and any(kw in key for kw in ("date", "timestamp", "at", "time")):
            parsed = self._try_parse_date(value)
            if parsed:
                return parsed.isoformat()

        return value

    def _clean_string(self, key: str, value) -> any:
        """Clean string values."""
        if not isinstance(value, str):
            return value

        value = value.strip()

        if key in self.LOWERCASE_FIELDS:
            value = value.lower()

        return value

    def _try_parse_date(self, value: str) -> datetime | None:
        """Try to parse a string as a datetime."""
        for pattern in self.DATE_PATTERNS:
            try:
                return datetime.strptime(value.strip(), pattern)
            except ValueError:
                continue
        return None
