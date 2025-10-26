"""Global configuration settings"""
import os
from pathlib import Path

# Project root
PROJECT_ROOT = Path(__file__).parent.parent

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
PARQUET_DATA_DIR = DATA_DIR / "parquet"

# Database
DATABASE_PATH = DATA_DIR / "analytics.db"

# Kafka settings
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_TOPICS = {
    "user_events": "user_events",
    "purchases": "purchases",
    "anomalies": "anomalies"
}

# Event simulator settings
EVENT_RATE = int(os.getenv("EVENT_RATE", "10"))  # Events per second
ANOMALY_RATE = float(os.getenv("ANOMALY_RATE", "0.05"))  # 5% anomalies

# Analytics settings
WINDOW_SIZE_SECONDS = 60  # 1 minute aggregation window
ANOMALY_THRESHOLD = 3.0  # Standard deviations for anomaly detection

# Dashboard settings
DASHBOARD_REFRESH_SECONDS = 2
DASHBOARD_HISTORY_HOURS = 24

# Data retention and limits
MAX_DATABASE_SIZE_MB = 100  # Maximum database size in MB
MAX_PARQUET_FILES = 50  # Maximum number of parquet files to keep
MAX_EVENTS_IN_MEMORY = 10000  # Maximum events to keep in memory
DATA_RETENTION_DAYS = 7  # Keep data for 7 days
CLEANUP_INTERVAL_HOURS = 6  # Run cleanup every 6 hours

# Products catalog
PRODUCT_CATEGORIES = [
    "Electronics",
    "Clothing",
    "Books",
    "Home & Garden",
    "Sports",
    "Toys",
    "Food & Beverage"
]

PRODUCTS = {
    "Electronics": [
        {"id": "E001", "name": "Laptop Pro", "price": 1299.99},
        {"id": "E002", "name": "Wireless Mouse", "price": 29.99},
        {"id": "E003", "name": "USB-C Hub", "price": 49.99},
        {"id": "E004", "name": "Mechanical Keyboard", "price": 149.99},
        {"id": "E005", "name": "4K Monitor", "price": 599.99},
    ],
    "Clothing": [
        {"id": "C001", "name": "Cotton T-Shirt", "price": 19.99},
        {"id": "C002", "name": "Denim Jeans", "price": 59.99},
        {"id": "C003", "name": "Sneakers", "price": 89.99},
        {"id": "C004", "name": "Winter Jacket", "price": 159.99},
        {"id": "C005", "name": "Baseball Cap", "price": 24.99},
    ],
    "Books": [
        {"id": "B001", "name": "Python Mastery", "price": 39.99},
        {"id": "B002", "name": "Data Engineering Guide", "price": 44.99},
        {"id": "B003", "name": "ML in Production", "price": 49.99},
        {"id": "B004", "name": "System Design", "price": 54.99},
        {"id": "B005", "name": "Clean Code", "price": 34.99},
    ],
}

# Ensure directories exist
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, PARQUET_DATA_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
