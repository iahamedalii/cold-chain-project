"""
Phase 9 â€” IoT data simulator.

Reads processed baseline sensor data (data/processed/shipment_sensor_data.csv)
and streams it to POST /api/sensor-data at a fixed interval, mimicking
real-time telemetry from truck-mounted sensors (as opposed to batch
uploading the whole file at once â€” see README for the batch vs streaming
discussion). Layers in scripted failure events (cooling failure, transport
delay, environmental spike) per shipment so the prediction/decision/routing
pipeline downstream has something realistic to react to.

Usage (from backend/, with the Flask server already running separately):
    python simulator/simulate.py
"""

import csv
import time
from datetime import datetime, timezone
import random
import sys
import os
from collections import defaultdict

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulator.config import API_BASE_URL, SEND_INTERVAL_SECONDS, DATASET_PATH
from simulator.failure_events import apply_cooling_failure, apply_environmental_spike

# Which shipment gets which scripted event, and at which reading index
# (0-based) it starts. Deterministic and documented â€” not random
# per-reading noise, per the Phase 9 requirement.
SCRIPTED_EVENTS = {
    1023: {"type": "cooling_failure", "start_index": 15},
    1024: {"type": "environmental_spike", "start_index": 10},
    1025: {"type": "transport_delay", "start_index": 12},
}


def load_dataset(path):
    by_shipment = defaultdict(list)
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["shipment_id"] = int(row["shipment_id"])
            row["temperature_c"] = float(row["temperature_c"])
            row["humidity_pct"] = float(row["humidity_pct"])
            row["light_lux"] = float(row["light_lux"])
            row["co2_ppm"] = float(row["co2_ppm"])
            by_shipment[row["shipment_id"]].append(row)
    for shipment_id in by_shipment:
        by_shipment[shipment_id].sort(key=lambda r: r["timestamp"])
    return by_shipment


def send_reading(reading):
    payload = {
        "shipment_id": reading["shipment_id"],
        "sensor_id": reading["sensor_id"],
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "temperature_c": round(reading["temperature_c"], 2),
        "humidity_pct": round(reading["humidity_pct"], 2),
        "light_lux": round(reading["light_lux"], 1),
        "co2_ppm": round(reading["co2_ppm"], 1),
    }
    try:
        resp = requests.post(f"{API_BASE_URL}/sensor-data", json=payload, timeout=5)
        status = resp.status_code
    except requests.exceptions.RequestException as e:
        status = f"FAILED ({e})"
    print(f"[{payload['timestamp']}] shipment {payload['shipment_id']} "
          f"temp={payload['temperature_c']}C -> {status}")
    return status


def maybe_trigger_prediction(shipment_id):
    """Periodically ask the backend to re-score risk â€” mirrors a real
    system re-scoring on a schedule rather than on every single reading."""
    try:
        resp = requests.post(f"{API_BASE_URL}/predict", json={"shipment_id": shipment_id}, timeout=5)
        print(f"  -> predict triggered for shipment {shipment_id}: {resp.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"  -> predict trigger failed for shipment {shipment_id}: {e}")


def run(readings_per_shipment_limit=None):
    dataset = load_dataset(DATASET_PATH)
    shipment_ids = list(dataset.keys())
    cursors = {sid: 0 for sid in shipment_ids}
    lengths = {
        sid: min(len(dataset[sid]), readings_per_shipment_limit or len(dataset[sid]))
        for sid in shipment_ids
    }

    print(f"Starting simulation for shipments: {shipment_ids}")
    print(f"Posting to {API_BASE_URL}/sensor-data every {SEND_INTERVAL_SECONDS}s per shipment\n")

    active = set(shipment_ids)
    while active:
        for shipment_id in list(active):
            idx = cursors[shipment_id]
            if idx >= lengths[shipment_id]:
                active.discard(shipment_id)
                continue

            reading = dataset[shipment_id][idx]
            event = SCRIPTED_EVENTS.get(shipment_id)
            send_delay = 0

            if event and idx >= event["start_index"]:
                step = idx - event["start_index"]
                if event["type"] == "cooling_failure":
                    reading = apply_cooling_failure(reading, step)
                elif event["type"] == "environmental_spike" and step == 0:
                    reading = apply_environmental_spike(reading)
                elif event["type"] == "transport_delay" and step == 0:
                    # Expected vs actual arrival: the reading's logical
                    # timestamp says now, but the truck (and its data) is
                    # actually running late â€” simulate that lag before
                    # sending, and log both times so it's visible.
                    send_delay = random.uniform(2.0, 4.0)
                    print(f"  [transport delay] shipment {shipment_id}: "
                          f"expected at reading {idx}, actual send delayed {send_delay:.1f}s")

            if send_delay:
                time.sleep(send_delay)

            send_reading(reading)
            cursors[shipment_id] += 1

            if cursors[shipment_id] % 5 == 0:
                maybe_trigger_prediction(shipment_id)

        time.sleep(SEND_INTERVAL_SECONDS)

    print("\nSimulation complete â€” all shipments finished streaming.")


if __name__ == "__main__":
    run()
