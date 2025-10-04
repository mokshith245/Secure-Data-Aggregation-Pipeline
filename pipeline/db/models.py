"""SQLAlchemy ORM models for the pipeline database."""

import datetime
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Text, Boolean, JSON, Index,
)
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class RawIngestedData(Base):
    """Stores raw data as ingested from each source before processing."""
    __tablename__ = "raw_ingested_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_name = Column(String(100), nullable=False, index=True)
    source_type = Column(String(50), nullable=False)
    record_id = Column(String(255), nullable=True)
    data = Column(JSON, nullable=False)
    data_hash = Column(String(64), nullable=False, index=True)
    ingested_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    is_valid = Column(Boolean, default=True)
    validation_errors = Column(Text, nullable=True)
    is_encrypted = Column(Boolean, default=False)
    encrypted_fields = Column(Text, nullable=True)

    __table_args__ = (
        Index("idx_source_ingested", "source_name", "ingested_at"),
    )


class AggregatedData(Base):
    """Stores processed and aggregated data ready for dashboard consumption."""
    __tablename__ = "aggregated_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_name = Column(String(100), nullable=False, index=True)
    category = Column(String(100), nullable=True, index=True)
    metric_name = Column(String(100), nullable=False)
    metric_value = Column(Float, nullable=False)
    record_count = Column(Integer, default=0)
    min_value = Column(Float, nullable=True)
    max_value = Column(Float, nullable=True)
    avg_value = Column(Float, nullable=True)
    std_dev = Column(Float, nullable=True)
    p50 = Column(Float, nullable=True)
    p95 = Column(Float, nullable=True)
    p99 = Column(Float, nullable=True)
    time_window_start = Column(DateTime, nullable=True)
    time_window_end = Column(DateTime, nullable=True)
    is_anomaly = Column(Boolean, default=False)
    anomaly_score = Column(Float, nullable=True)
    aggregated_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    __table_args__ = (
        Index("idx_agg_source_metric", "source_name", "metric_name"),
        Index("idx_agg_anomaly", "is_anomaly"),
    )


class PipelineAuditLog(Base):
    """Audit trail for all pipeline operations."""
    __tablename__ = "pipeline_audit_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    operation = Column(String(100), nullable=False)
    component = Column(String(100), nullable=False)
    source_name = Column(String(100), nullable=True)
    record_count = Column(Integer, nullable=True)
    status = Column(String(20), nullable=False)  # success, failure, warning
    duration_ms = Column(Float, nullable=True)
    details = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)

    __table_args__ = (
        Index("idx_audit_timestamp", "timestamp"),
        Index("idx_audit_operation", "operation"),
    )


class User(Base):
    """Dashboard users with role-based access control."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="viewer")  # admin, analyst, viewer
    email = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
