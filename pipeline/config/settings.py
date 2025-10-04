"""Application settings using Pydantic Settings for configuration management."""

from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field


class DatabaseSettings(BaseSettings):
    database_url: str = Field(
        default="postgresql+asyncpg://pipeline_user:pipeline_pass@localhost:5432/secure_pipeline",
        alias="DATABASE_URL",
    )
    sqlite_fallback: bool = Field(default=True, alias="SQLITE_FALLBACK")
    sqlite_path: str = Field(default="./pipeline_data.db", alias="SQLITE_PATH")

    @property
    def effective_url(self) -> str:
        """Return SQLite URL if fallback is enabled, otherwise PostgreSQL."""
        if self.sqlite_fallback:
            return f"sqlite+aiosqlite:///{self.sqlite_path}"
        return self.database_url

    model_config = {"env_file": ".env", "extra": "ignore"}


class EncryptionSettings(BaseSettings):
    master_password: str = Field(
        default="ChangeMeInProduction!2024",
        alias="ENCRYPTION_MASTER_PASSWORD",
    )
    salt: str = Field(
        default="a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6",
        alias="ENCRYPTION_SALT",
    )

    model_config = {"env_file": ".env", "extra": "ignore"}


class JWTSettings(BaseSettings):
    secret: str = Field(default="YourSuperSecretJWTKey_ChangeInProduction!2024", alias="JWT_SECRET")
    issuer: str = Field(default="SecureDataDashboard", alias="JWT_ISSUER")
    audience: str = Field(default="DashboardUsers", alias="JWT_AUDIENCE")
    expiry_hours: int = Field(default=1, alias="JWT_EXPIRY_HOURS")

    model_config = {"env_file": ".env", "extra": "ignore"}


class PipelineSettings(BaseSettings):
    concurrency: int = Field(default=5, alias="PIPELINE_CONCURRENCY")
    batch_size: int = Field(default=1000, alias="PIPELINE_BATCH_SIZE")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    model_config = {"env_file": ".env", "extra": "ignore"}


class MLSettings(BaseSettings):
    anomaly_threshold: float = Field(default=0.05, alias="ANOMALY_THRESHOLD")
    epochs: int = Field(default=50, alias="ML_EPOCHS")
    batch_size: int = Field(default=32, alias="ML_BATCH_SIZE")

    model_config = {"env_file": ".env", "extra": "ignore"}


class Settings:
    """Aggregated settings container."""

    def __init__(self):
        self.database = DatabaseSettings()
        self.encryption = EncryptionSettings()
        self.jwt = JWTSettings()
        self.pipeline = PipelineSettings()
        self.ml = MLSettings()
        self.base_dir = Path(__file__).parent.parent.parent
        self.sample_data_dir = Path(__file__).parent.parent / "sample_data"


settings = Settings()
