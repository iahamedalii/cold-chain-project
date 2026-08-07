"""
Generates a synthetic "processed" cold-chain sensor dataset as a stand-in
for the real data pipeline's output (data/processed/*.csv). Produces
baseline (healthy) readings only â€” the simulator layers failure events on
top at runtime, so this file represents what a normal, on-schedule
shipment's telemetry looks like.

Run once: python scripts/generate_sample_dataset.py
"""

import csv
import os
import random
from datetime import datetime, timedelta

OUTPUT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "processed", "shipment_sensor_data.csv",
)

SHIPMENTS = [1023, 1024, 1025]
READINGS_PER_SHIPMENT = 60
INTERVAL_MINUTES = 10
BASE_TEMP_C = 4.0
BASE_HUMIDITY_PCT = 55.0
BASE_LIGHT_LUX = 20.0
BASE_CO2_PPM = 420.0


def generate():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    start_time = datetime(2026, 8, 4, 6, 0, 0)

    with open(OUTPUT_PATH, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["shipment_id", "sensor_id", "timestamp", "temperature_c",
                          "humidity_pct", "light_lux", "co2_ppm"])

        for shipment_id in SHIPMENTS:
            sensor_id = f"SENSOR_{shipment_id}"
            for i in range(READINGS_PER_SHIPMENT):
                ts = start_time + timedelta(minutes=INTERVAL_MINUTES * i)
                # Small realistic sensor jitter around baseline â€” normal-
                # condition noise, distinct from the scripted failure
                # events the simulator layers on top later.
                temp = BASE_TEMP_C + random.uniform(-0.4, 0.4)
                humidity = BASE_HUMIDITY_PCT + random.uniform(-3.0, 3.0)
                light = max(0.0, BASE_LIGHT_LUX + random.uniform(-5.0, 5.0))
                co2 = BASE_CO2_PPM + random.uniform(-20.0, 20.0)

                writer.writerow([
                    shipment_id, sensor_id, ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    round(temp, 2), round(humidity, 2), round(light, 1), round(co2, 1),
                ])

    print(f"Wrote {len(SHIPMENTS) * READINGS_PER_SHIPMENT} rows to {OUTPUT_PATH}")


if __name__ == "__main__":
    generate()
