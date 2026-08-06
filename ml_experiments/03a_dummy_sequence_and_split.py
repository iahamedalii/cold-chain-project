import pandas as pd
import numpy as np

df = pd.read_csv("data/processed/engineered_shipments.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values(["shipment_id", "timestamp"]).reset_index(drop=True)

# Feature columns fed into the LSTM (exclude IDs, timestamp, and the label itself)
FEATURE_COLS = [
    "temperature_c", "humidity_pct", "light_lux", "co2_ppm",
    "temp_change_rate", "humidity_change_rate", "temp_moving_avg",
    "max_temp_exposure", "time_outside_safe_range_minutes",
    "cumulative_thermal_exposure", "delivery_delay_hours", "distance_remaining_km"
]
LABEL_COL = "spoilage_label"
SEQ_LEN = 60

# --- Step A: chronological split by shipment_id ---
unique_ids = sorted(df["shipment_id"].unique())  # sorted = chronological order proxy
n = len(unique_ids)
train_end = int(n * 0.70)
val_end = int(n * 0.85)

train_ids = unique_ids[:train_end]
val_ids = unique_ids[train_end:val_end]
test_ids = unique_ids[val_end:]

print(f"Total shipments: {n}")
print(f"Train: {len(train_ids)} | Val: {len(val_ids)} | Test: {len(test_ids)}")

# --- Step B: build (num_shipments, 60, n_features) tensors ---
def build_tensors(shipment_ids, df):
    X, y = [], []
    for sid in shipment_ids:
        shipment_df = df[df["shipment_id"] == sid].sort_values("timestamp")
        if len(shipment_df) != SEQ_LEN:
            print(f"WARNING: shipment {sid} has {len(shipment_df)} rows, expected {SEQ_LEN} — skipping")
            continue
        X.append(shipment_df[FEATURE_COLS].values)          # shape: (60, n_features)
        y.append(shipment_df[LABEL_COL].values[-1])          # label = spoilage state at final timestep
    return np.array(X, dtype=np.float32), np.array(y, dtype=np.float32)

X_train, y_train = build_tensors(train_ids, df)
X_val, y_val = build_tensors(val_ids, df)
X_test, y_test = build_tensors(test_ids, df)

print(f"\nX_train shape: {X_train.shape} | y_train shape: {y_train.shape}")
print(f"X_val shape:   {X_val.shape} | y_val shape:   {y_val.shape}")
print(f"X_test shape:  {X_test.shape} | y_test shape:  {y_test.shape}")

# --- Step C: save as .npy files for fast reloading in the next script ---
np.save("data/processed/X_train.npy", X_train)
np.save("data/processed/y_train.npy", y_train)
np.save("data/processed/X_val.npy", X_val)
np.save("data/processed/y_val.npy", y_val)
np.save("data/processed/X_test.npy", X_test)
np.save("data/processed/y_test.npy", y_test)

print("\nSaved all tensors to data/processed/")