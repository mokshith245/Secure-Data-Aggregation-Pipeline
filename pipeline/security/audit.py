"""Pipeline audit logging for tracking all operations."""

import time
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from pipeline.db.models import PipelineAuditLog


class AuditLogger:
    """Logs pipeline operations to the audit trail."""

    def __init__(self, session: AsyncSession):
        self._session = session
        self._logs: list[PipelineAuditLog] = []

    async def log(
        self,
        operation: str,
        component: str,
        status: str = "success",
        source_name: str | None = None,
        record_count: int | None = None,
        duration_ms: float | None = None,
        details: str | None = None,
        error_message: str | None = None,
    ):
        """Record an audit log entry."""
        entry = PipelineAuditLog(
            timestamp=datetime.utcnow(),
            operation=operation,
            component=component,
            source_name=source_name,
            record_count=record_count,
            status=status,
            duration_ms=duration_ms,
            details=details,
            error_message=error_message,
        )
        self._session.add(entry)
        self._logs.append(entry)

    async def flush(self):
        """Commit all pending audit log entries."""
        await self._session.commit()

    @property
    def entries(self) -> list[PipelineAuditLog]:
        return list(self._logs)


class TimedOperation:
    """Context manager for timing and audit-logging operations."""

    def __init__(self, audit: AuditLogger, operation: str, component: str, source_name: str | None = None):
        self._audit = audit
        self._operation = operation
        self._component = component
        self._source_name = source_name
        self._start: float = 0
        self.record_count: int | None = None
        self.details: str | None = None

    async def __aenter__(self):
        self._start = time.perf_counter()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        duration_ms = (time.perf_counter() - self._start) * 1000
        if exc_type is not None:
            await self._audit.log(
                operation=self._operation,
                component=self._component,
                source_name=self._source_name,
                status="failure",
                duration_ms=duration_ms,
                error_message=str(exc_val),
            )
        else:
            await self._audit.log(
                operation=self._operation,
                component=self._component,
                source_name=self._source_name,
                status="success",
                record_count=self.record_count,
                duration_ms=duration_ms,
                details=self.details,
            )
        return False  # Don't suppress exceptions
