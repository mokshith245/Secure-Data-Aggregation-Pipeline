"""Pydantic-based schema validation for ingested records."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, ValidationError


class GenericRecord(BaseModel):
    """Flexible validation schema for ingested data records."""
    source_name: str
    source_type: str
    record_id: str | None = None
    data: dict[str, Any]
    data_hash: str = Field(min_length=64, max_length=64)
    ingested_at: str


class NumericFieldValidator(BaseModel):
    """Validates that numeric fields are within reasonable bounds."""
    value: float = Field(ge=-1e9, le=1e9)


class ValidationResult:
    """Result of validating a batch of records."""

    def __init__(self):
        self.valid_records: list[dict] = []
        self.invalid_records: list[tuple[dict, str]] = []

    @property
    def valid_count(self) -> int:
        return len(self.valid_records)

    @property
    def invalid_count(self) -> int:
        return len(self.invalid_records)

    @property
    def total(self) -> int:
        return self.valid_count + self.invalid_count


class DataValidator:
    """Validates ingested records against schemas."""

    # Fields that should contain numeric values
    NUMERIC_FIELDS = {
        "quantity", "unit_price", "total_amount", "stock_quantity", "unit_cost",
        "salary", "performance_score", "response_time_ms", "temperature_c",
        "pressure_kpa", "vibration_mm_s", "revenue", "expenses", "profit",
        "price", "volume", "login_count", "total_spent", "impact_score",
        "payload_value", "humidity_pct", "wind_speed_kmh", "pressure_hpa",
        "budget_allocated", "budget_used_pct", "headcount", "battery_pct",
    }

    def validate_batch(self, records: list[dict]) -> ValidationResult:
        """Validate a batch of records."""
        result = ValidationResult()
        for record in records:
            errors = self._validate_record(record)
            if errors:
                record_with_errors = dict(record)
                record_with_errors["is_valid"] = False
                record_with_errors["validation_errors"] = "; ".join(errors)
                result.invalid_records.append((record_with_errors, "; ".join(errors)))
            else:
                record["is_valid"] = True
                result.valid_records.append(record)
        return result

    def _validate_record(self, record: dict) -> list[str]:
        """Validate a single record, returning a list of error messages."""
        errors = []

        # Structural validation
        try:
            GenericRecord(**record)
        except ValidationError as e:
            errors.append(f"Schema: {e.error_count()} errors")
            return errors

        # Data-level validation
        data = record.get("data", {})
        for field_name, value in data.items():
            if field_name in self.NUMERIC_FIELDS and value is not None:
                try:
                    num = float(value)
                    if num < -1e8 or num > 1e8:
                        errors.append(f"{field_name}={value} out of range")
                except (ValueError, TypeError):
                    errors.append(f"{field_name}={value} not numeric")

        # Check for missing critical fields
        if not data:
            errors.append("Empty data payload")

        return errors
