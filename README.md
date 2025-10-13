# Secure Data Aggregation Pipeline

A full-stack data pipeline that ingests data from 12 sources, processes and encrypts it, detects anomalies using ML, and visualizes everything through a role-based dashboard.

## Architecture

```
[12 Data Sources] → [Python Async Pipeline] → [PostgreSQL/SQLite] → [.NET Dashboard API] → [HTML/JS Frontend]
                          ↓                          ↓
                    [TensorFlow ML]          [AES-256 Encryption]
                    [Anomaly Detection]      [JWT Auth + RBAC]
```

## Data Sources

| # | Source | Type | Records |
|---|--------|------|---------|
| 1 | Sales Data | CSV | 500 |
| 2 | Inventory | JSON | 300 |
| 3 | Transactions | XML | 400 |
| 4 | Weather API | REST (simulated) | 200 |
| 5 | Employees | PostgreSQL (simulated) | 250 |
| 6 | Server Logs | SQLite | 600 |
| 7 | Sensor Readings | Parquet | 1000 |
| 8 | Financial Reports | Excel | 200 |
| 9 | Stock Trades | WebSocket (simulated) | 500 |
| 10 | Tech News | RSS | 150 |
| 11 | User Profiles | GraphQL (simulated) | 180 |
| 12 | IoT Events | MQTT (simulated) | 350 |

## Tech Stack

**Pipeline:** Python, SQLAlchemy (async), Pandas, TensorFlow, Cryptography, Rich

**Dashboard:** ASP.NET 8, EF Core, JWT, BCrypt, Chart.js

**Security:** AES-256-GCM encryption, PBKDF2 key derivation, RBAC (Admin/Analyst/Viewer)

## Setup

```bash
# Clone
git clone https://github.com/mokshith245/Secure-Data-Aggregation-Pipeline.git
cd Secure-Data-Aggregation-Pipeline

# Python setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Generate sample data
python pipeline/sample_data/generate_sample_data.py

# Run the pipeline
python pipeline/run_pipeline.py
```

## Dashboard

```bash
dotnet run --project dashboard/SecureDataDashboard --urls http://localhost:5000
```

Open http://localhost:5000 and login with one of the default accounts:

| User | Password | Role |
|------|----------|------|
| admin | SecureP@ss123 | Admin - full access |
| analyst | Analyst@123 | Analyst - read all data, export |
| viewer | Viewer@123 | Viewer - dashboards only |

## Pipeline Stages

1. **Ingestion** - Async parallel fetch from all 12 sources
2. **Validation** - Pydantic schema and range checks
3. **Transformation** - Cleaning, normalization, type coercion
4. **Deduplication** - SHA-256 hash-based duplicate removal
5. **Encryption** - AES-256-GCM on sensitive fields (emails, names)
6. **Storage** - Raw records persisted to database
7. **Aggregation** - Statistical summaries (sum, avg, percentiles, std dev)
8. **Anomaly Detection** - Autoencoder model flags outliers
9. **Final Storage** - Aggregated data stored for dashboard consumption
