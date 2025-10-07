"""Async parallel ingestion orchestrator with semaphore-based concurrency control."""

import asyncio
import time
from dataclasses import dataclass, field

from pipeline.config.settings import settings
from pipeline.ingestion.base_source import BaseSource


@dataclass
class IngestionResult:
    """Result of ingesting from a single source."""
    source_name: str
    source_type: str
    record_count: int
    duration_ms: float
    success: bool
    error: str | None = None


@dataclass
class OrchestrationResult:
    """Aggregate result of the full ingestion run."""
    results: list[IngestionResult] = field(default_factory=list)
    total_records: int = 0
    total_duration_ms: float = 0
    successful_sources: int = 0
    failed_sources: int = 0
    all_records: list[dict] = field(default_factory=list)


class IngestionOrchestrator:
    """Orchestrates parallel async ingestion from multiple data sources."""

    def __init__(self, sources: list[BaseSource], concurrency: int | None = None):
        self.sources = sources
        self.concurrency = concurrency or settings.pipeline.concurrency
        self._semaphore = asyncio.Semaphore(self.concurrency)

    async def _ingest_source(self, source: BaseSource) -> tuple[IngestionResult, list[dict]]:
        """Ingest from a single source with semaphore control."""
        async with self._semaphore:
            start = time.perf_counter()
            try:
                records = await source.fetch()
                duration = (time.perf_counter() - start) * 1000
                return IngestionResult(
                    source_name=source.name,
                    source_type=source.source_type,
                    record_count=len(records),
                    duration_ms=round(duration, 2),
                    success=True,
                ), records
            except Exception as e:
                duration = (time.perf_counter() - start) * 1000
                return IngestionResult(
                    source_name=source.name,
                    source_type=source.source_type,
                    record_count=0,
                    duration_ms=round(duration, 2),
                    success=False,
                    error=str(e),
                ), []

    async def run(self) -> OrchestrationResult:
        """Run all sources in parallel with concurrency limits."""
        overall_start = time.perf_counter()
        result = OrchestrationResult()

        tasks = [self._ingest_source(source) for source in self.sources]
        completed = await asyncio.gather(*tasks)

        for ingestion_result, records in completed:
            result.results.append(ingestion_result)
            result.all_records.extend(records)
            if ingestion_result.success:
                result.successful_sources += 1
                result.total_records += ingestion_result.record_count
            else:
                result.failed_sources += 1

        result.total_duration_ms = round((time.perf_counter() - overall_start) * 1000, 2)
        return result
