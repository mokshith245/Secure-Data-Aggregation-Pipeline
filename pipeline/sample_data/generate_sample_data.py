"""Generate realistic sample data for all 12 source types with intentional anomalies."""

import csv
import json
import random
import sqlite3
import string
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

DATA_DIR = Path(__file__).parent
random.seed(42)
np.random.seed(42)

CATEGORIES = ["Electronics", "Clothing", "Food", "Furniture", "Sports", "Books", "Toys", "Health"]
REGIONS = ["North", "South", "East", "West", "Central"]


def random_date(start_days_ago=365):
    return datetime.now() - timedelta(
        days=random.randint(0, start_days_ago),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
    )


def inject_anomaly(value, probability=0.05):
    """Randomly inject anomalous values."""
    if random.random() < probability:
        return value * random.choice([5, 10, 0.01, -1, 50])
    return value


# 1. CSV - Sales Data
def generate_csv_sales():
    filepath = DATA_DIR / "sales_data.csv"
    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "transaction_id", "date", "category", "product_name", "quantity",
            "unit_price", "total_amount", "region", "customer_id", "payment_method",
        ])
        for i in range(500):
            cat = random.choice(CATEGORIES)
            qty = inject_anomaly(random.randint(1, 20))
            price = inject_anomaly(round(random.uniform(5, 500), 2))
            writer.writerow([
                f"TXN-{i+1:05d}",
                random_date().strftime("%Y-%m-%d %H:%M:%S"),
                cat,
                f"{cat}_Product_{random.randint(1,50)}",
                int(qty),
                price,
                round(qty * price, 2),
                random.choice(REGIONS),
                f"CUST-{random.randint(1,200):04d}",
                random.choice(["Credit Card", "Debit Card", "Cash", "Wire Transfer"]),
            ])
    print(f"  Generated: {filepath.name} (500 records)")


# 2. JSON - Inventory Data
def generate_json_inventory():
    filepath = DATA_DIR / "inventory_data.json"
    records = []
    for i in range(300):
        cat = random.choice(CATEGORIES)
        stock = inject_anomaly(random.randint(0, 1000))
        records.append({
            "sku": f"SKU-{i+1:05d}",
            "product_name": f"{cat}_Item_{random.randint(1,50)}",
            "category": cat,
            "stock_quantity": int(stock),
            "reorder_level": random.randint(10, 100),
            "unit_cost": round(inject_anomaly(random.uniform(2, 300)), 2),
            "supplier": f"Supplier_{random.randint(1,20)}",
            "warehouse": random.choice(["WH-A", "WH-B", "WH-C", "WH-D"]),
            "last_restocked": random_date(90).isoformat(),
            "is_active": random.random() > 0.1,
        })
    with open(filepath, "w") as f:
        json.dump(records, f, indent=2)
    print(f"  Generated: {filepath.name} (300 records)")


# 3. XML - Transaction Data
def generate_xml_transactions():
    filepath = DATA_DIR / "transactions_data.xml"
    root = ET.Element("transactions")
    for i in range(400):
        txn = ET.SubElement(root, "transaction")
        ET.SubElement(txn, "id").text = f"XML-TXN-{i+1:05d}"
        ET.SubElement(txn, "timestamp").text = random_date().isoformat()
        ET.SubElement(txn, "type").text = random.choice(["purchase", "refund", "exchange", "subscription"])
        amount = inject_anomaly(round(random.uniform(10, 2000), 2))
        ET.SubElement(txn, "amount").text = str(amount)
        ET.SubElement(txn, "currency").text = random.choice(["USD", "EUR", "GBP", "JPY"])
        ET.SubElement(txn, "status").text = random.choice(["completed", "pending", "failed", "reversed"])
        customer = ET.SubElement(txn, "customer")
        ET.SubElement(customer, "name").text = f"Customer_{random.randint(1,200)}"
        ET.SubElement(customer, "email").text = f"user{random.randint(1,200)}@example.com"
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(filepath, encoding="unicode", xml_declaration=True)
    print(f"  Generated: {filepath.name} (400 records)")


# 4. REST API data (JSON for simulation)
def generate_rest_api_data():
    filepath = DATA_DIR / "api_weather_data.json"
    cities = ["New York", "London", "Tokyo", "Sydney", "Berlin", "Mumbai", "São Paulo", "Cairo"]
    records = []
    for _ in range(200):
        temp = inject_anomaly(round(random.uniform(-10, 45), 1))
        records.append({
            "city": random.choice(cities),
            "temperature_c": temp,
            "humidity_pct": round(random.uniform(10, 100), 1),
            "wind_speed_kmh": round(inject_anomaly(random.uniform(0, 80)), 1),
            "pressure_hpa": round(random.uniform(980, 1050), 1),
            "condition": random.choice(["sunny", "cloudy", "rainy", "snowy", "stormy", "foggy"]),
            "recorded_at": random_date(30).isoformat(),
        })
    with open(filepath, "w") as f:
        json.dump(records, f, indent=2)
    print(f"  Generated: {filepath.name} (200 records)")


# 5. PostgreSQL source data (stored in SQLite for simulation)
def generate_postgres_data():
    filepath = DATA_DIR / "postgres_employees.db"
    if filepath.exists():
        filepath.unlink()
    conn = sqlite3.connect(filepath)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE employees (
            employee_id TEXT PRIMARY KEY, name TEXT, department TEXT,
            salary REAL, hire_date TEXT, performance_score REAL, is_remote INTEGER
        )
    """)
    departments = ["Engineering", "Sales", "Marketing", "HR", "Finance", "Operations"]
    for i in range(250):
        salary = inject_anomaly(round(random.uniform(35000, 180000), 2))
        c.execute("INSERT INTO employees VALUES (?,?,?,?,?,?,?)", (
            f"EMP-{i+1:04d}",
            f"Employee_{i+1}",
            random.choice(departments),
            salary,
            random_date(1000).strftime("%Y-%m-%d"),
            round(inject_anomaly(random.uniform(1, 5)), 2),
            random.randint(0, 1),
        ))
    conn.commit()
    conn.close()
    print(f"  Generated: {filepath.name} (250 records)")


# 6. SQLite source data
def generate_sqlite_data():
    filepath = DATA_DIR / "sqlite_logs.db"
    if filepath.exists():
        filepath.unlink()
    conn = sqlite3.connect(filepath)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE server_logs (
            log_id TEXT PRIMARY KEY, timestamp TEXT, level TEXT,
            service TEXT, message TEXT, response_time_ms REAL, status_code INTEGER
        )
    """)
    services = ["auth-service", "api-gateway", "data-processor", "notification-service", "scheduler"]
    levels = ["INFO", "WARNING", "ERROR", "DEBUG"]
    for i in range(600):
        rt = inject_anomaly(round(random.uniform(10, 500), 2))
        c.execute("INSERT INTO server_logs VALUES (?,?,?,?,?,?,?)", (
            f"LOG-{i+1:06d}",
            random_date(60).isoformat(),
            random.choices(levels, weights=[60, 20, 15, 5])[0],
            random.choice(services),
            f"Request processed for endpoint /api/v1/resource/{random.randint(1,100)}",
            rt,
            random.choices([200, 201, 400, 401, 403, 404, 500], weights=[50, 10, 10, 5, 5, 10, 10])[0],
        ))
    conn.commit()
    conn.close()
    print(f"  Generated: {filepath.name} (600 records)")


# 7. Parquet - Sensor Data
def generate_parquet_sensors():
    filepath = DATA_DIR / "sensor_readings.parquet"
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq

        n = 1000
        sensor_ids = [f"SENSOR-{random.randint(1,30):03d}" for _ in range(n)]
        timestamps = [random_date(30).isoformat() for _ in range(n)]
        temperatures = [inject_anomaly(round(random.uniform(15, 85), 2)) for _ in range(n)]
        pressures = [inject_anomaly(round(random.uniform(900, 1100), 2)) for _ in range(n)]
        vibrations = [inject_anomaly(round(random.uniform(0, 10), 3)) for _ in range(n)]

        table = pa.table({
            "sensor_id": sensor_ids,
            "timestamp": timestamps,
            "temperature_c": temperatures,
            "pressure_kpa": pressures,
            "vibration_mm_s": vibrations,
            "status": [random.choice(["normal", "warning", "critical"]) for _ in range(n)],
            "battery_pct": [round(random.uniform(5, 100), 1) for _ in range(n)],
        })
        pq.write_table(table, filepath)
        print(f"  Generated: {filepath.name} (1000 records)")
    except ImportError:
        # Fallback: write as JSON
        fallback = DATA_DIR / "sensor_readings.json"
        records = []
        for i in range(1000):
            records.append({
                "sensor_id": f"SENSOR-{random.randint(1,30):03d}",
                "timestamp": random_date(30).isoformat(),
                "temperature_c": inject_anomaly(round(random.uniform(15, 85), 2)),
                "pressure_kpa": inject_anomaly(round(random.uniform(900, 1100), 2)),
                "vibration_mm_s": inject_anomaly(round(random.uniform(0, 10), 3)),
                "status": random.choice(["normal", "warning", "critical"]),
                "battery_pct": round(random.uniform(5, 100), 1),
            })
        with open(fallback, "w") as f:
            json.dump(records, f, indent=2)
        print(f"  Generated: {fallback.name} (1000 records, JSON fallback)")


# 8. Excel - Financial Data
def generate_excel_financial():
    filepath = DATA_DIR / "financial_reports.xlsx"
    try:
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Quarterly Reports"
        headers = ["report_id", "quarter", "year", "revenue", "expenses", "profit",
                    "department", "budget_allocated", "budget_used_pct", "headcount"]
        ws.append(headers)
        for i in range(200):
            revenue = inject_anomaly(round(random.uniform(50000, 5000000), 2))
            expenses = inject_anomaly(round(random.uniform(30000, 4000000), 2))
            ws.append([
                f"FIN-{i+1:04d}",
                f"Q{random.randint(1,4)}",
                random.randint(2020, 2024),
                revenue,
                expenses,
                round(revenue - expenses, 2),
                random.choice(["Engineering", "Sales", "Marketing", "Operations", "R&D"]),
                round(random.uniform(100000, 2000000), 2),
                round(inject_anomaly(random.uniform(50, 110)), 1),
                random.randint(5, 200),
            ])
        wb.save(filepath)
        print(f"  Generated: {filepath.name} (200 records)")
    except ImportError:
        # Fallback to CSV
        fallback = DATA_DIR / "financial_reports.csv"
        with open(fallback, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["report_id", "quarter", "year", "revenue", "expenses", "profit",
                             "department", "budget_allocated", "budget_used_pct", "headcount"])
            for i in range(200):
                revenue = inject_anomaly(round(random.uniform(50000, 5000000), 2))
                expenses = inject_anomaly(round(random.uniform(30000, 4000000), 2))
                writer.writerow([
                    f"FIN-{i+1:04d}", f"Q{random.randint(1,4)}", random.randint(2020, 2024),
                    revenue, expenses, round(revenue - expenses, 2),
                    random.choice(["Engineering", "Sales", "Marketing", "Operations", "R&D"]),
                    round(random.uniform(100000, 2000000), 2),
                    round(inject_anomaly(random.uniform(50, 110)), 1), random.randint(5, 200),
                ])
        print(f"  Generated: {fallback.name} (200 records, CSV fallback)")


# 9. WebSocket data (JSON for simulation)
def generate_websocket_data():
    filepath = DATA_DIR / "websocket_trades.json"
    symbols = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "META", "NVDA", "JPM"]
    records = []
    for i in range(500):
        price = inject_anomaly(round(random.uniform(50, 800), 2))
        records.append({
            "trade_id": f"WS-{i+1:06d}",
            "symbol": random.choice(symbols),
            "price": price,
            "volume": int(inject_anomaly(random.randint(10, 10000))),
            "side": random.choice(["buy", "sell"]),
            "timestamp": random_date(7).isoformat(),
            "exchange": random.choice(["NYSE", "NASDAQ", "LSE"]),
        })
    with open(filepath, "w") as f:
        json.dump(records, f, indent=2)
    print(f"  Generated: {filepath.name} (500 records)")


# 10. RSS Feed (XML)
def generate_rss_feed():
    filepath = DATA_DIR / "rss_tech_news.xml"
    root = ET.Element("rss", version="2.0")
    channel = ET.SubElement(root, "channel")
    ET.SubElement(channel, "title").text = "Tech News Feed"
    ET.SubElement(channel, "description").text = "Sample technology news RSS feed"
    topics = ["AI", "Cloud", "Security", "Blockchain", "IoT", "DevOps", "Mobile", "Data Science"]
    for i in range(150):
        item = ET.SubElement(channel, "item")
        topic = random.choice(topics)
        ET.SubElement(item, "title").text = f"{topic}: News Article #{i+1}"
        ET.SubElement(item, "description").text = (
            f"This article covers developments in {topic}. "
            f"Sentiment: {random.choice(['positive', 'negative', 'neutral'])}. "
            f"Impact score: {round(inject_anomaly(random.uniform(1, 10)), 1)}"
        )
        ET.SubElement(item, "pubDate").text = random_date(30).strftime("%a, %d %b %Y %H:%M:%S +0000")
        ET.SubElement(item, "link").text = f"https://example.com/news/{i+1}"
        ET.SubElement(item, "category").text = topic
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(filepath, encoding="unicode", xml_declaration=True)
    print(f"  Generated: {filepath.name} (150 records)")


# 11. GraphQL data (JSON for simulation)
def generate_graphql_data():
    filepath = DATA_DIR / "graphql_users.json"
    records = []
    for i in range(180):
        records.append({
            "user_id": f"GQL-{i+1:04d}",
            "username": f"user_{''.join(random.choices(string.ascii_lowercase, k=6))}",
            "email": f"user{i+1}@example.com",
            "account_type": random.choice(["free", "basic", "premium", "enterprise"]),
            "login_count": int(inject_anomaly(random.randint(1, 500))),
            "total_spent": round(inject_anomaly(random.uniform(0, 5000)), 2),
            "signup_date": random_date(730).strftime("%Y-%m-%d"),
            "last_active": random_date(30).isoformat(),
            "country": random.choice(["US", "UK", "DE", "JP", "BR", "IN", "AU", "CA"]),
        })
    with open(filepath, "w") as f:
        json.dump(records, f, indent=2)
    print(f"  Generated: {filepath.name} (180 records)")


# 12. MQTT data (JSON for simulation)
def generate_mqtt_data():
    filepath = DATA_DIR / "mqtt_iot_events.json"
    device_types = ["thermostat", "camera", "door_lock", "light", "smoke_detector", "motion_sensor"]
    records = []
    for i in range(350):
        dtype = random.choice(device_types)
        records.append({
            "event_id": f"MQTT-{i+1:06d}",
            "device_id": f"IOT-{random.randint(1,50):03d}",
            "device_type": dtype,
            "topic": f"home/{dtype}/status",
            "payload": {
                "value": inject_anomaly(round(random.uniform(0, 100), 2)),
                "unit": {"thermostat": "°C", "camera": "fps", "door_lock": "state",
                         "light": "lux", "smoke_detector": "ppm", "motion_sensor": "events"}[dtype],
                "battery": round(random.uniform(10, 100), 1),
            },
            "qos": random.choice([0, 1, 2]),
            "timestamp": random_date(14).isoformat(),
            "retained": random.random() > 0.7,
        })
    with open(filepath, "w") as f:
        json.dump(records, f, indent=2)
    print(f"  Generated: {filepath.name} (350 records)")


def main():
    print("Generating sample data for 12 source types...")
    print()
    generate_csv_sales()
    generate_json_inventory()
    generate_xml_transactions()
    generate_rest_api_data()
    generate_postgres_data()
    generate_sqlite_data()
    generate_parquet_sensors()
    generate_excel_financial()
    generate_websocket_data()
    generate_rss_feed()
    generate_graphql_data()
    generate_mqtt_data()
    print()
    print(f"All sample data generated in: {DATA_DIR}")


if __name__ == "__main__":
    main()
