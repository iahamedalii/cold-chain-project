import numpy as np
import pandas as pd
from tensorflow import keras
from sklearn.metrics import accuracy_score, roc_auc_score

DATA_PREFIX = "real"
N_PASSES = 100
MODEL_PATH = f"backend/app/ml/lstm_spoilage_model_{DATA_PREFIX}.keras"

model = keras.models.load_model(MODEL_PATH)
X_test = np.load(f"data/processed/{DATA_PREFIX}_X_test.npy")
y_test = np.load(f"data/processed/{DATA_PREFIX}_y_test.npy")

standard_preds = model.predict(X_test, verbose=0).flatten()

mc_preds_all = np.array([
    model(X_test, training=True).numpy().flatten()
    for _ in range(N_PASSES)
])
mc_mean = mc_preds_all.mean(axis=0)
mc_std = mc_preds_all.std(axis=0)

comparison = pd.DataFrame({
    "shipment_index": range(len(y_test)),
    "true_label": y_test.astype(int),
    "standard_lstm_risk": np.round(standard_preds, 4),
    "mc_dropout_risk": np.round(mc_mean, 4),
    "mc_dropout_uncertainty": np.round(mc_std, 4)
})

standard_binary = (standard_preds > 0.5).astype(int)
mc_binary = (mc_mean > 0.5).astype(int)

standard_acc = accuracy_score(y_test, standard_binary)
standard_auc = roc_auc_score(y_test, standard_preds)
mc_acc = accuracy_score(y_test, mc_binary)
mc_auc = roc_auc_score(y_test, mc_mean)

print("=" * 60)
print(f"STANDARD LSTM  vs  LSTM + MC DROPOUT - Side by Side ('{DATA_PREFIX}' data)")
print("=" * 60)
print(comparison.to_string(index=False))

print("\n" + "=" * 60)
print("Summary Metrics")
print("=" * 60)
print(f"Standard LSTM   -> Accuracy: {standard_acc:.4f} | AUC: {standard_auc:.4f} | No confidence estimate")
print(f"LSTM+MC Dropout -> Accuracy: {mc_acc:.4f} | AUC: {mc_auc:.4f} | Mean uncertainty: {mc_std.mean():.4f}")

comparison.to_csv(f"docs/lstm_vs_mc_dropout_comparison_{DATA_PREFIX}.csv", index=False)

summary = pd.DataFrame([
    {"Approach": "Standard LSTM", "Accuracy": round(standard_acc, 4), "AUC": round(standard_auc, 4), "Uncertainty Estimate": "No"},
    {"Approach": "LSTM + MC Dropout", "Accuracy": round(mc_acc, 4), "AUC": round(mc_auc, 4), "Uncertainty Estimate": f"Yes (mean +/-{mc_std.mean():.4f})"}
])
summary.to_csv(f"docs/final_model_summary_{DATA_PREFIX}.csv", index=False)

print(f"\nSaved detailed comparison to docs/lstm_vs_mc_dropout_comparison_{DATA_PREFIX}.csv")
print(f"Saved summary table to docs/final_model_summary_{DATA_PREFIX}.csv")