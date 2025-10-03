#!/bin/bash
set -e

echo "=== Secure Data Aggregation Pipeline - Setup ==="

# Python setup
echo "[1/4] Setting up Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo "[2/4] Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create __init__.py files
echo "[3/4] Creating package structure..."
touch pipeline/__init__.py
touch pipeline/config/__init__.py
touch pipeline/db/__init__.py
touch pipeline/ingestion/__init__.py
touch pipeline/ingestion/sources/__init__.py
touch pipeline/processing/__init__.py
touch pipeline/ml/__init__.py
touch pipeline/security/__init__.py
touch pipeline/sample_data/__init__.py

# Generate sample data
echo "[4/4] Generating sample data..."
python pipeline/sample_data/generate_sample_data.py

echo ""
echo "=== Setup Complete ==="
echo "To run the pipeline:  python pipeline/run_pipeline.py"
echo "To run the dashboard: cd dashboard/SecureDataDashboard && dotnet run"
