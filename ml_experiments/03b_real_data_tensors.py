import pandas as pd
import numpy as np
import os

SEQ_LEN = 60
FEATURE_COLS = [
    "temperature_c", "humidity_pct", "light_lux", "co2_ppm",
    "temp_change_rate", "humidity_change_rate", "temp_moving_avg",
    "max_temp_exposure", "time_outside_safe_range_minutes",
    "cumulative_thermal_exposure", "delivery_delay_hours", "distance_remaining_km"
]
LABEL_COL = "spoilage_label"

def build_tensors(csv_path):
    df = pd.read_csv(csv_path)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values(["shipment_id", "timestamp"]).reset_index(drop=True)

    X, y = [], []
    skipped = 0
    for sid, group in df.groupby("shipment_id"):
        group = group.sort_values("timestamp")
        if len(group) != SEQ_LEN:
            skipped += 1
            continue
        X.append(group[FEATURE_COLS].values)
        y.append(group[LABEL_COL].values[-1])

    if skipped:
        print(f"  WARNING: skipped {skipped} shipments with != {SEQ_LEN} rows")

    return np.array(X, dtype=np.float32), np.array(y, dtype=np.float32)

os.makedirs("data/processed", exist_ok=True)

print("Building train tensors...")
X_train, y_train = build_tensors("data/processed/train.csv")
print(f"  X_train: {X_train.shape}, y_train: {y_train.shape}")

print("Building val tensors...")
X_val, y_val = build_tensors("data/processed/val.csv")
print(f"  X_val: {X_val.shape}, y_val: {y_val.shape}")

print("Building test tensors...")
X_test, y_test = build_tensors("data/processed/test.csv")
print(f"  X_test: {X_test.shape}, y_test: {y_test.shape}")

# Saved with a "real_" prefix so they never get confused with dummy tensors
np.save("data/processed/real_X_train.npy", X_train)
np.save("data/processed/real_y_train.npy", y_train)
np.save("data/processed/real_X_val.npy", X_val)
np.save("data/processed/real_y_val.npy", y_val)
np.save("data/processed/real_X_test.npy", X_test)
np.save("data/processed/real_y_test.npy", y_test)

print("\nSaved all REAL tensors to data/processed/ (prefixed with real_)")