import pandas as pd, numpy as np
import os

np.random.seed(42)
fruits = ["Orange", "Banana", "Pineapple", "Tomato"]
rows = []
for shipment_id in range(1, 201):
    fruit = np.random.choice(fruits)
    degrading = np.random.rand() < 0.3
    base_temp, base_hum, base_co2, base_light = 22, 90, 360, 12
    for t in range(60):
        drift = (t / 60) * 6 if degrading else 0
        temperature_c = base_temp + drift + np.random.normal(0, 0.5)
        humidity_pct = base_hum + drift * 0.5 + np.random.normal(0, 1)
        co2_ppm = base_co2 + drift * 5 + np.random.normal(0, 3)
        light_lux = base_light + np.random.normal(0, 2)
        spoilage_label = int(temperature_c > 24 or co2_ppm > 380)
        rows.append({"shipment_id": shipment_id, "timestamp": pd.Timestamp("2026-01-01") + pd.Timedelta(minutes=10*t),
            "fruit_type": fruit, "temperature_c": temperature_c, "humidity_pct": humidity_pct,
            "light_lux": light_lux, "co2_ppm": co2_ppm, "spoilage_label": spoilage_label})

os.makedirs("data/processed", exist_ok=True)
out_path = "data/processed/dummy_shipments.csv"
pd.DataFrame(rows).to_csv(out_path, index=False)
print(f"Saved {len(rows)} rows to {out_path}")