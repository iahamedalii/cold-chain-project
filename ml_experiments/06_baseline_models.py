import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
from xgboost import XGBClassifier

# --- CONFIG ---
DATA_PREFIX = "real"   # options: "real" or "dummy"
# --------------

FEATURE_COLS = [
    "temperature_c", "humidity_pct", "light_lux", "co2_ppm",
    "temp_change_rate", "humidity_change_rate", "temp_moving_avg",
    "max_temp_exposure", "time_outside_safe_range_minutes",
    "cumulative_thermal_exposure", "delivery_delay_hours", "distance_remaining_km"
]
LABEL_COL = "spoilage_label"

if DATA_PREFIX == "real":
    train_df = pd.read_csv("data/processed/train.csv")
    val_df = pd.read_csv("data/processed/val.csv")
    test_df = pd.read_csv("data/processed/test.csv")
else:
    df = pd.read_csv("data/processed/engineered_shipments.csv")
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values(["shipment_id", "timestamp"]).reset_index(drop=True)
    unique_ids = sorted(df["shipment_id"].unique())
    n = len(unique_ids)
    train_ids = unique_ids[:int(n * 0.70)]
    val_ids = unique_ids[int(n * 0.70):int(n * 0.85)]
    test_ids = unique_ids[int(n * 0.85):]
    train_df = df[df["shipment_id"].isin(train_ids)]
    val_df = df[df["shipment_id"].isin(val_ids)]
    test_df = df[df["shipment_id"].isin(test_ids)]

X_train, y_train = train_df[FEATURE_COLS], train_df[LABEL_COL]
X_val, y_val = val_df[FEATURE_COLS], val_df[LABEL_COL]
X_test, y_test = test_df[FEATURE_COLS], test_df[LABEL_COL]

print(f"Training on '{DATA_PREFIX}' data")
print(f"Train rows: {len(X_train)} | Val rows: {len(X_val)} | Test rows: {len(X_test)}")

models = {
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
    "Gradient Boosting": GradientBoostingClassifier(random_state=42),
    "XGBoost": XGBClassifier(eval_metric="logloss", random_state=42)
}

results = []
for name, model in models.items():
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    probs = model.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, preds)
    auc = roc_auc_score(y_test, probs)
    results.append({"Model": name, "Test Accuracy": round(acc, 4), "Test AUC": round(auc, 4)})
    print(f"{name}: accuracy={acc:.4f}, AUC={auc:.4f}")

results_df = pd.DataFrame(results)
out_path = f"docs/baseline_comparison_{DATA_PREFIX}.csv"
results_df.to_csv(out_path, index=False)
print(f"\nSaved comparison table to {out_path}")
print(results_df.to_string(index=False))