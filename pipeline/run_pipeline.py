"""Main pipeline entry point - orchestrates ingestion, processing, ML, and storage."""

import asyncio
import sys
import time
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.table import Table

from pipeline.config.settings import settings
from pipeline.db.connection import init_db, close_db, async_session
from pipeline.db.models import RawIngestedData, AggregatedData
from pipeline.ingestion.orchestrator import IngestionOrchestrator
from pipeline.ingestion.sources.csv_source import CSVSource
from pipeline.ingestion.sources.json_source import JSONSource
from pipeline.ingestion.sources.xml_source import XMLSource
from pipeline.ingestion.sources.rest_api_source import RESTAPISource
from pipeline.ingestion.sources.postgres_source import PostgresSource
from pipeline.ingestion.sources.sqlite_source import SQLiteSource
from pipeline.ingestion.sources.parquet_source import ParquetSource
from pipeline.ingestion.sources.excel_source import ExcelSource
from pipeline.ingestion.sources.websocket_source import WebSocketSource
from pipeline.ingestion.sources.rss_source import RSSSource
from pipeline.ingestion.sources.graphql_source import GraphQLSource
from pipeline.ingestion.sources.mqtt_source import MQTTSource
from pipeline.processing.validator import DataValidator
from pipeline.processing.transformer import DataTransformer
from pipeline.processing.deduplicator import Deduplicator
from pipeline.processing.aggregator import DataAggregator
from pipeline.ml.anomaly_detector import AnomalyDetector
from pipeline.security.key_manager import get_encryptor
from pipeline.security.audit import AuditLogger, TimedOperation

console = Console()

# Sensitive fields that should be encrypted
SENSITIVE_FIELDS = {"email", "name", "customer_name", "username"}


def build_sources() -> list:
    """Build all 12 data source instances."""
    data_dir = settings.sample_data_dir
    sources = [
        CSVSource(data_dir / "sales_data.csv"),
        JSONSource(data_dir / "inventory_data.json"),
        XMLSource(data_dir / "transactions_data.xml"),
        RESTAPISource(data_dir / "api_weather_data.json"),
        PostgresSource(data_dir / "postgres_employees.db"),
        SQLiteSource(data_dir / "sqlite_logs.db"),
        ParquetSource(data_dir / "sensor_readings.parquet"),
        ExcelSource(data_dir / "financial_reports.xlsx"),
        WebSocketSource(data_dir / "websocket_trades.json"),
        RSSSource(data_dir / "rss_tech_news.xml"),
        GraphQLSource(data_dir / "graphql_users.json"),
        MQTTSource(data_dir / "mqtt_iot_events.json"),
    ]
    return sources


async def run_pipeline():
    """Execute the full pipeline."""
    overall_start = time.perf_counter()
    console.print(Panel.fit(
        "[bold blue]Secure Data Aggregation Pipeline[/bold blue]\n"
        "[dim]AES-256 Encryption | TensorFlow Anomaly Detection | 12 Sources[/dim]",
        border_style="blue",
    ))
    console.print()

    # ── Initialize ──
    with console.status("[bold green]Initializing database..."):
        await init_db()
    console.print("[green]✓[/green] Database initialized")

    async with async_session() as session:
        audit = AuditLogger(session)

        # ── Stage 1: Ingestion ──
        console.print("\n[bold cyan]━━━ Stage 1: Data Ingestion ━━━[/bold cyan]")
        async with TimedOperation(audit, "ingestion", "orchestrator") as op:
            sources = build_sources()
            orchestrator = IngestionOrchestrator(sources)

            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                TimeElapsedColumn(),
                console=console,
            ) as progress:
                task = progress.add_task("Ingesting from 12 sources...", total=1)
                result = await orchestrator.run()
                progress.update(task, completed=1)

            op.record_count = result.total_records
            op.details = f"{result.successful_sources} sources succeeded, {result.failed_sources} failed"

        # Print ingestion results table
        ing_table = Table(title="Ingestion Results", show_lines=True)
        ing_table.add_column("Source", style="cyan")
        ing_table.add_column("Type", style="dim")
        ing_table.add_column("Records", justify="right")
        ing_table.add_column("Time (ms)", justify="right")
        ing_table.add_column("Status")
        for r in result.results:
            status = "[green]✓[/green]" if r.success else f"[red]✗ {r.error}[/red]"
            ing_table.add_row(r.source_name, r.source_type, str(r.record_count),
                              f"{r.duration_ms:.1f}", status)
        console.print(ing_table)
        console.print(f"[green]Total records ingested: {result.total_records}[/green]")

        all_records = result.all_records

        # ── Stage 2: Validation ──
        console.print("\n[bold cyan]━━━ Stage 2: Validation ━━━[/bold cyan]")
        async with TimedOperation(audit, "validation", "validator") as op:
            validator = DataValidator()
            validation = validator.validate_batch(all_records)
            op.record_count = validation.total
            op.details = f"{validation.valid_count} valid, {validation.invalid_count} invalid"
        console.print(f"[green]✓[/green] Valid: {validation.valid_count} | "
                       f"[yellow]Invalid: {validation.invalid_count}[/yellow]")

        # ── Stage 3: Transformation ──
        console.print("\n[bold cyan]━━━ Stage 3: Transformation ━━━[/bold cyan]")
        async with TimedOperation(audit, "transformation", "transformer") as op:
            transformer = DataTransformer()
            transformed = transformer.transform_batch(validation.valid_records)
            op.record_count = len(transformed)
        console.print(f"[green]✓[/green] Transformed {len(transformed)} records")

        # ── Stage 4: Deduplication ──
        console.print("\n[bold cyan]━━━ Stage 4: Deduplication ━━━[/bold cyan]")
        async with TimedOperation(audit, "deduplication", "deduplicator") as op:
            deduplicator = Deduplicator()
            unique_records, dupes_removed = deduplicator.deduplicate(transformed)
            op.record_count = len(unique_records)
            op.details = f"{dupes_removed} duplicates removed"
        console.print(f"[green]✓[/green] Unique: {len(unique_records)} | "
                       f"[yellow]Duplicates removed: {dupes_removed}[/yellow]")

        # ── Stage 5: Encryption ──
        console.print("\n[bold cyan]━━━ Stage 5: Encryption ━━━[/bold cyan]")
        async with TimedOperation(audit, "encryption", "security") as op:
            encryptor = get_encryptor()
            encrypted_count = 0
            for record in unique_records:
                data = record.get("data", {})
                sensitive = [f for f in SENSITIVE_FIELDS if f in data]
                if sensitive:
                    encrypted_data, enc_fields = encryptor.encrypt_fields(data, sensitive)
                    record["data"] = encrypted_data
                    record["is_encrypted"] = True
                    record["encrypted_fields"] = ",".join(enc_fields)
                    encrypted_count += 1
            op.record_count = encrypted_count
            op.details = f"Fields: {', '.join(SENSITIVE_FIELDS)}"
        console.print(f"[green]✓[/green] Encrypted sensitive fields in {encrypted_count} records")

        # ── Stage 6: Store Raw Data ──
        console.print("\n[bold cyan]━━━ Stage 6: Store Raw Data ━━━[/bold cyan]")
        async with TimedOperation(audit, "store_raw", "database") as op:
            stored = 0
            for record in unique_records:
                entry = RawIngestedData(
                    source_name=record["source_name"],
                    source_type=record["source_type"],
                    record_id=record.get("record_id"),
                    data=record["data"],
                    data_hash=record["data_hash"],
                    is_valid=record.get("is_valid", True),
                    validation_errors=record.get("validation_errors"),
                    is_encrypted=record.get("is_encrypted", False),
                    encrypted_fields=record.get("encrypted_fields"),
                )
                session.add(entry)
                stored += 1
            await session.commit()
            op.record_count = stored
        console.print(f"[green]✓[/green] Stored {stored} raw records in database")

        # ── Stage 7: Aggregation ──
        console.print("\n[bold cyan]━━━ Stage 7: Aggregation ━━━[/bold cyan]")
        async with TimedOperation(audit, "aggregation", "aggregator") as op:
            aggregator = DataAggregator()
            aggregations = aggregator.aggregate(unique_records)
            op.record_count = len(aggregations)
        console.print(f"[green]✓[/green] Generated {len(aggregations)} aggregation records")

        # ── Stage 8: Anomaly Detection ──
        console.print("\n[bold cyan]━━━ Stage 8: Anomaly Detection (ML) ━━━[/bold cyan]")
        async with TimedOperation(audit, "anomaly_detection", "ml") as op:
            detector = AnomalyDetector()
            with console.status("[bold green]Training autoencoder model..."):
                train_result = detector.train(aggregations)
            console.print(f"  Model: {train_result.get('status', 'unknown')} | "
                          f"Samples: {train_result.get('samples', 0)} | "
                          f"Threshold: {train_result.get('threshold', 'N/A')}")

            aggregations = detector.detect(aggregations)
            anomaly_count = sum(1 for a in aggregations if a.get("is_anomaly"))
            op.record_count = len(aggregations)
            op.details = f"{anomaly_count} anomalies detected"
        console.print(f"[green]✓[/green] Anomalies detected: [red]{anomaly_count}[/red] / {len(aggregations)}")

        # ── Stage 9: Store Aggregated Data ──
        console.print("\n[bold cyan]━━━ Stage 9: Store Aggregated Data ━━━[/bold cyan]")
        async with TimedOperation(audit, "store_aggregated", "database") as op:
            for agg in aggregations:
                entry = AggregatedData(
                    source_name=agg["source_name"],
                    category=agg.get("category"),
                    metric_name=agg["metric_name"],
                    metric_value=agg["metric_value"],
                    record_count=agg.get("record_count", 0),
                    min_value=agg.get("min_value"),
                    max_value=agg.get("max_value"),
                    avg_value=agg.get("avg_value"),
                    std_dev=agg.get("std_dev"),
                    p50=agg.get("p50"),
                    p95=agg.get("p95"),
                    p99=agg.get("p99"),
                    is_anomaly=agg.get("is_anomaly", False),
                    anomaly_score=agg.get("anomaly_score"),
                )
                session.add(entry)
            await session.commit()
            op.record_count = len(aggregations)
        console.print(f"[green]✓[/green] Stored {len(aggregations)} aggregated records")

        # ── Flush Audit Log ──
        await audit.flush()

    # ── Summary ──
    total_time = (time.perf_counter() - overall_start) * 1000
    console.print()
    summary = Table(title="Pipeline Summary", show_lines=True)
    summary.add_column("Metric", style="bold")
    summary.add_column("Value", justify="right")
    summary.add_row("Sources Processed", f"{result.successful_sources}/{len(result.results)}")
    summary.add_row("Records Ingested", str(result.total_records))
    summary.add_row("Valid Records", str(validation.valid_count))
    summary.add_row("Duplicates Removed", str(dupes_removed))
    summary.add_row("Records Stored", str(stored))
    summary.add_row("Aggregations Generated", str(len(aggregations)))
    summary.add_row("Anomalies Detected", str(anomaly_count))
    summary.add_row("Encrypted Records", str(encrypted_count))
    summary.add_row("Total Pipeline Time", f"{total_time:.0f} ms")
    console.print(summary)

    await close_db()
    console.print("\n[bold green]Pipeline completed successfully![/bold green]")


if __name__ == "__main__":
    asyncio.run(run_pipeline())
