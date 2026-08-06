import pandas as pd

df = pd.read_csv("data/processed/dummy_shipments.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values(["shipment_id", "timestamp"]).reset_index(drop=True)

grouped_temp = df.groupby("shipment_id")["temperature_c"]
grouped_hum = df.groupby("shipment_id")["humidity_pct"]

df["temp_change_rate"] = grouped_temp.diff().fillna(0)
df["humidity_change_rate"] = grouped_hum.diff().fillna(0)
df["temp_moving_avg"] = grouped_temp.transform(lambda x: x.rolling(window=5, min_periods=1).mean())
df["max_temp_exposure"] = grouped_temp.cummax()
df["time_outside_safe_range_minutes"] = grouped_temp.transform(
    lambda x: ((x > 24).astype(int) * 10).cumsum()
)
df["cumulative_thermal_exposure"] = grouped_temp.cumsum()

df["delivery_delay_hours"] = 0.0
df["distance_remaining_km"] = 0.0

out_path = "data/processed/engineered_shipments.csv"
df.to_csv(out_path, index=False)

print(f"Saved {df.shape[0]} rows, {df.shape[1]} columns to {out_path}")
print(f"Shipments: {df['shipment_id'].nunique()}")
print(f"Any missing values left? {df.isna().sum().sum()}")