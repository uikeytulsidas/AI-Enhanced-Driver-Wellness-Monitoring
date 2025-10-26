# app/utils/logger.py
import csv
from pathlib import Path
from datetime import datetime

LOG_PATH = Path(__file__).resolve().parent.parent / "app_logs.csv"

def log_event(event_type, data):
    first = not LOG_PATH.exists()
    with open(LOG_PATH, "a", newline="") as f:
        writer = csv.writer(f)
        if first:
            writer.writerow(["timestamp", "event", "data"])
        writer.writerow([datetime.utcnow().isoformat(), event_type, str(data)])
