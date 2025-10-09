"""Feature extraction and scaling for anomaly detection."""

import numpy as np


class FeatureEngineer:
    """Extracts and scales numeric features from aggregated data for ML models."""

    def __init__(self):
        self._mean: np.ndarray | None = None
        self._std: np.ndarray | None = None
        self._feature_names: list[str] = []

    FEATURE_FIELDS = [
        "metric_value", "record_count", "min_value", "max_value",
        "avg_value", "std_dev", "p50", "p95", "p99",
    ]

    def extract_features(self, aggregations: list[dict]) -> np.ndarray:
        """Extract numeric feature matrix from aggregation records."""
        self._feature_names = self.FEATURE_FIELDS
        rows = []
        for agg in aggregations:
            row = []
            for field in self.FEATURE_FIELDS:
                val = agg.get(field)
                try:
                    row.append(float(val) if val is not None else 0.0)
                except (ValueError, TypeError):
                    row.append(0.0)
            rows.append(row)

        if not rows:
            return np.array([]).reshape(0, len(self.FEATURE_FIELDS))

        return np.array(rows, dtype=np.float64)

    def fit_transform(self, features: np.ndarray) -> np.ndarray:
        """Fit scaler on data and transform (StandardScaler)."""
        if features.size == 0:
            return features

        self._mean = np.mean(features, axis=0)
        self._std = np.std(features, axis=0)
        # Avoid division by zero
        self._std[self._std == 0] = 1.0

        return (features - self._mean) / self._std

    def transform(self, features: np.ndarray) -> np.ndarray:
        """Transform using previously fitted parameters."""
        if self._mean is None or self._std is None:
            raise RuntimeError("FeatureEngineer has not been fitted yet")
        return (features - self._mean) / self._std

    @property
    def feature_names(self) -> list[str]:
        return self._feature_names
