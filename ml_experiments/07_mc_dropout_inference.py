import numpy as np
from tensorflow import keras
from datetime import datetime, timezone

DATA_PREFIX = "real"   # options: "real" or "dummy"
N_FORWARD_PASSES = 100
MODEL_VERSION = "lstm_mc_dropout_v1"
MODEL_PATH = f"backend/app/ml/lstm_spoilage_model_{DATA_PREFIX}.keras"

model = keras.models.load_model(MODEL_PATH)

def predict_with_uncertainty(model, X, n_passes=N_FORWARD_PASSES):
    preds = np.array([
        model(X, training=True).numpy().flatten()
        for _ in range(n_passes)
    ])
    mean_pred = preds.mean(axis=0)
    std_pred = preds.std(axis=0)
    return mean_pred, std_pred


def predict_shipment(model, X_single_shipment, shipment_id):
    mean_pred, std_pred = predict_with_uncertainty(model, X_single_shipment)
    return {
        "shipment_id": int(shipment_id),
        "spoilage_risk": round(float(mean_pred[0]), 4),
        "uncertainty": round(float(std_pred[0]), 4),
        "model_version": MODEL_VERSION,
        "prediction_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    }


if __name__ == "__main__":
    X_test = np.load(f"data/processed/{DATA_PREFIX}_X_test.npy")
    y_test = np.load(f"data/processed/{DATA_PREFIX}_y_test.npy")

    print(f"Running MC Dropout with {N_FORWARD_PASSES} forward passes per shipment (on '{DATA_PREFIX}' data)...\n")

    first_shipment = X_test[0:1]
    single_passes = np.array([
        model(first_shipment, training=True).numpy().flatten()[0]
        for _ in range(5)
    ])
    print("Sample of individual forward passes (first 5 of 100, for illustration):")
    for i, p in enumerate(single_passes, 1):
        print(f"  Pass {i}: {p*100:.1f}%")

    mean_pred, std_pred = predict_with_uncertainty(model, first_shipment)
    print(f"  → Mean: {mean_pred[0]*100:.1f}%  → Std Dev (uncertainty): ±{std_pred[0]*100:.1f}%\n")

    print("Sample contract-shaped outputs:")
    for i in range(min(5, len(X_test))):
        result = predict_shipment(model, X_test[i:i+1], shipment_id=1000 + i)
        print(result)