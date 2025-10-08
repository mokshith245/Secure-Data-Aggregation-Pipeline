"""Statistical aggregation engine for processed data."""

import statistics
from collections import defaultdict
from datetime import datetime


class DataAggregator:
    """Computes statistical aggregations grouped by source and category."""

    # Numeric fields to aggregate per source type
    SOURCE_METRICS = {
        "csv_sales": ["quantity", "unit_price", "total_amount"],
        "json_inventory": ["stock_quantity", "unit_cost"],
        "xml_transactions": ["amount"],
        "rest_api_weather": ["temperature_c", "humidity_pct", "wind_speed_kmh"],
        "postgresql": ["salary", "performance_score"],
        "sqlite": ["response_time_ms", "status_code"],
        "parquet_sensors": ["temperature_c", "pressure_kpa", "vibration_mm_s"],
        "excel_financial": ["revenue", "expenses", "profit", "budget_used_pct"],
        "websocket_trades": ["price", "volume"],
        "rss_tech_news": ["impact_score"],
        "graphql_users": ["login_count", "total_spent"],
        "mqtt_iot_events": ["payload_value", "battery_pct"],
    }

    def aggregate(self, records: list[dict]) -> list[dict]:
        """Aggregate records into statistical summaries."""
        # Group records by source
        by_source: dict[str, list[dict]] = defaultdict(list)
        for record in records:
            source = record.get("source_name", "unknown")
            by_source[source].append(record.get("data", {}))

        aggregations = []
        now = datetime.utcnow()

        for source_name, data_records in by_source.items():
            # Determine which metrics to compute
            metrics = self._get_metrics_for_source(source_name)

            # Group by category if available
            by_category: dict[str, list[dict]] = defaultdict(list)
            for data in data_records:
                cat = data.get("category", data.get("department", data.get("device_type", "all")))
                by_category[str(cat) if cat else "all"].append(data)

            for category, cat_records in by_category.items():
                for metric in metrics:
                    values = self._extract_numeric_values(cat_records, metric)
                    if not values:
                        continue

                    agg = {
                        "source_name": source_name,
                        "category": category,
                        "metric_name": metric,
                        "metric_value": round(sum(values), 4),
                        "record_count": len(values),
                        "min_value": round(min(values), 4),
                        "max_value": round(max(values), 4),
                        "avg_value": round(statistics.mean(values), 4),
                        "std_dev": round(statistics.stdev(values), 4) if len(values) > 1 else 0,
                        "p50": round(self._percentile(values, 50), 4),
                        "p95": round(self._percentile(values, 95), 4),
                        "p99": round(self._percentile(values, 99), 4),
                        "time_window_start": now.isoformat(),
                        "time_window_end": now.isoformat(),
                        "is_anomaly": False,
                        "anomaly_score": None,
                        "aggregated_at": now.isoformat(),
                    }
                    aggregations.append(agg)

        return aggregations

    def _get_metrics_for_source(self, source_name: str) -> list[str]:
        """Get the list of metrics to compute for a given source."""
        for key, metrics in self.SOURCE_METRICS.items():
            if key in source_name:
                return metrics
        return []

    @staticmethod
    def _extract_numeric_values(records: list[dict], field: str) -> list[float]:
        """Extract numeric values for a field from a list of records."""
        values = []
        for record in records:
            val = record.get(field)
            if val is not None:
                try:
                    values.append(float(val))
                except (ValueError, TypeError):
                    continue
        return values

    @staticmethod
    def _percentile(values: list[float], pct: float) -> float:
        """Compute a percentile value."""
        sorted_vals = sorted(values)
        n = len(sorted_vals)
        if n == 0:
            return 0
        idx = (pct / 100) * (n - 1)
        lower = int(idx)
        upper = min(lower + 1, n - 1)
        fraction = idx - lower
        return sorted_vals[lower] + fraction * (sorted_vals[upper] - sorted_vals[lower])
