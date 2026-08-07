# Data Dictionary — Processed Shipment Dataset

Applies identically to `data/processed/train.csv`, `val.csv`, and `test.csv` (headers confirmed identical across all three, August 2026). Column order in the actual files may differ slightly from this table — all code reads columns by name, not position, so order is not significant.

## Provenance

Ground truth: Mendeley "Multi-Parameter Fruit Spoilage" dataset (~10,996 real lab-measured readings: Orange, Banana, Pineapple, Tomato). A Logistic Regression trained on that real data (`label_fn()`) provides the labeling function for every simulated reading below, so every `spoilage_label` traces back to a learned pattern in real sensor data rather than an arbitrary rule. On top of that ground truth, ~500-1000 simulated shipment trajectories were generated — 70% "stable" (values oscillate around the real Good-class mean), 30% "degrading" (values drift from Good-class mean toward Bad-class mean starting at a randomized point) — each 60 timesteps at 10-minute intervals. Splits are chronological by `shipment_id` (not by row, to avoid data leakage): 70% train / 15% val / 15% test.

## Columns

| Column | Type | Description |
|---|---|---|
| `shipment_id` | integer | Groups all readings belonging to one simulated shipment's journey. Unique per shipment, repeated once per timestep. |
| `timestamp` | datetime | Simulated reading time, 10 minutes apart, starting from a fixed base date. |
| `fruit_type` | categorical | Orange, Banana, Pineapple, or Tomato — sampled per shipment, weighted by the real Mendeley dataset's fruit distribution. Renamed from raw `Fruit`. |
| `temperature_c` | float | Sensor temperature reading, °C. Renamed from raw `Temp`. |
| `humidity_pct` | float | Sensor relative humidity reading, %. Renamed from raw `Humid (%)`. |
| `light_lux` | float | Sensor light exposure reading, lux. Renamed from raw `Light (Fux)` (typo in original source column corrected). |
| `co2_ppm` | float | Sensor CO2 concentration reading, ppm — a spoilage indicator as fruit emits CO2 while decaying. Renamed from raw `CO2 (pmm)` (typo corrected). |
| `spoilage_label` | binary (0/1) | Ground-truth target. 0 = Good, 1 = Bad. Assigned by `label_fn()`, a Logistic Regression trained on the real Mendeley rows using `temperature_c, humidity_pct, light_lux, co2_ppm, fruit_type`. |
| `temp_change_rate` | float | Engineered. Difference in `temperature_c` from the previous timestep within the same `shipment_id`. |
| `humidity_change_rate` | float | Engineered. Difference in `humidity_pct` from the previous timestep within the same `shipment_id`. |
| `temp_moving_avg` | float | Engineered. 5-step rolling average of `temperature_c` within the same `shipment_id`. |
| `max_temp_exposure` | float | Engineered. Running maximum of `temperature_c` seen so far within the same `shipment_id`. |
| `time_outside_safe_range_minutes` | float | Engineered. Cumulative minutes `temperature_c` has exceeded the fruit-specific safe threshold (derived from the real dataset's Good-class statistics), within the same `shipment_id`. |
| `cumulative_thermal_exposure` | float | Engineered. Σ max(0, `temperature_c` − safe_threshold) × Δt across the shipment so far — the Q10-style cumulative exposure metric. |
| `delivery_delay_hours` | float | Simulated. Log-normal distributed, mean 1-3 hours, assigned once per shipment. |
| `distance_remaining_km` | float | Simulated. Linearly decreases from a randomized starting distance to 0 across the shipment's 60 timesteps. |

## Notes for the report / paper

- Columns `shipment_id` through `spoilage_label` are either directly real (sensor readings) or grounded in a classifier trained on real data (`spoilage_label`) — this is the section to cite when justifying data legitimacy.
- The 8 engineered columns (`temp_change_rate` through `distance_remaining_km`) are derived features computed on top of the above, not independently measured — useful to state explicitly when describing the feature engineering methodology.
- LSTM sequence generation uses a sliding window of 10 timesteps across these columns; traditional ML baselines (Random Forest, XGBoost, etc.) consume the same columns as flat tabular rows.
- Splits are by `shipment_id`, chronologically, not by row — stated here so it doesn't need re-deriving when writing up the methodology section.