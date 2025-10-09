"""TensorFlow autoencoder for anomaly detection in aggregated data."""

import numpy as np

from pipeline.config.settings import settings
from pipeline.ml.feature_engineer import FeatureEngineer


class AnomalyDetector:
    """Autoencoder-based anomaly detection.

    Architecture: input → 16 → 8 → 3 (latent) → 8 → 16 → input
    Anomalies are records with high reconstruction error.
    """

    def __init__(self):
        self.feature_engineer = FeatureEngineer()
        self.model = None
        self.threshold = settings.ml.anomaly_threshold
        self._is_fitted = False

    def _build_model(self, input_dim: int):
        """Build the autoencoder model."""
        try:
            import tensorflow as tf

            # Encoder
            inputs = tf.keras.Input(shape=(input_dim,))
            encoded = tf.keras.layers.Dense(16, activation="relu")(inputs)
            encoded = tf.keras.layers.Dense(8, activation="relu")(encoded)
            latent = tf.keras.layers.Dense(3, activation="relu", name="latent")(encoded)

            # Decoder
            decoded = tf.keras.layers.Dense(8, activation="relu")(latent)
            decoded = tf.keras.layers.Dense(16, activation="relu")(decoded)
            outputs = tf.keras.layers.Dense(input_dim, activation="linear")(decoded)

            self.model = tf.keras.Model(inputs, outputs)
            self.model.compile(optimizer="adam", loss="mse")
        except ImportError:
            self.model = None

    def train(self, aggregations: list[dict]) -> dict:
        """Train the autoencoder on aggregated data."""
        features = self.feature_engineer.extract_features(aggregations)
        if features.size == 0 or len(features) < 5:
            return {"status": "skipped", "reason": "insufficient data"}

        scaled = self.feature_engineer.fit_transform(features)

        try:
            self._build_model(scaled.shape[1])
            if self.model is None:
                return self._fallback_train(scaled, aggregations)

            self.model.fit(
                scaled, scaled,
                epochs=settings.ml.epochs,
                batch_size=min(settings.ml.batch_size, len(scaled)),
                shuffle=True,
                verbose=0,
            )
            self._is_fitted = True

            # Compute reconstruction errors to set threshold
            reconstructed = self.model.predict(scaled, verbose=0)
            errors = np.mean(np.square(scaled - reconstructed), axis=1)
            self.threshold = float(np.percentile(errors, 95))

            return {
                "status": "trained",
                "samples": len(scaled),
                "threshold": round(self.threshold, 6),
                "mean_error": round(float(np.mean(errors)), 6),
            }
        except Exception:
            return self._fallback_train(scaled, aggregations)

    def _fallback_train(self, scaled: np.ndarray, aggregations: list[dict]) -> dict:
        """Statistical fallback when TensorFlow is unavailable."""
        self._fallback_mean = np.mean(scaled, axis=0)
        self._fallback_std = np.std(scaled, axis=0)
        self._fallback_std[self._fallback_std == 0] = 1.0
        self._is_fitted = True
        self.model = None  # Mark as using fallback

        z_scores = np.abs((scaled - self._fallback_mean) / self._fallback_std)
        max_z = np.max(z_scores, axis=1)
        self.threshold = float(np.percentile(max_z, 95))

        return {
            "status": "trained_fallback",
            "samples": len(scaled),
            "threshold": round(self.threshold, 6),
            "method": "z-score",
        }

    def detect(self, aggregations: list[dict]) -> list[dict]:
        """Score each aggregation for anomalies. Returns updated aggregations."""
        if not self._is_fitted:
            return aggregations

        features = self.feature_engineer.extract_features(aggregations)
        if features.size == 0:
            return aggregations

        scaled = self.feature_engineer.transform(features)

        if self.model is not None:
            # TensorFlow prediction
            try:
                reconstructed = self.model.predict(scaled, verbose=0)
                errors = np.mean(np.square(scaled - reconstructed), axis=1)
            except Exception:
                errors = self._fallback_score(scaled)
        else:
            errors = self._fallback_score(scaled)

        # Mark anomalies
        for i, agg in enumerate(aggregations):
            score = float(errors[i])
            agg["anomaly_score"] = round(score, 6)
            agg["is_anomaly"] = score > self.threshold

        return aggregations

    def _fallback_score(self, scaled: np.ndarray) -> np.ndarray:
        """Z-score based anomaly scoring fallback."""
        if not hasattr(self, "_fallback_mean"):
            return np.zeros(len(scaled))
        z_scores = np.abs((scaled - self._fallback_mean) / self._fallback_std)
        return np.max(z_scores, axis=1)
