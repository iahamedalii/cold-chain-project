"""
inference.py

Wraps the Phase 4/5 LSTM + MC Dropout model for use by the Flask API.
Replicates the exact feature engineering from
ml_experiments/02_feature_engineering.py and the windowing from
ml_experiments/03b_real_data_tensors.py, so live predictions match
what the model was trained on.

KNOWN LIMITATION: the model requires exactly SEQ_LEN=60 sensor
readings per shipment (same constraint used at training time --
shipments with != 60 rows were excluded). A shipment needs at least
60 stored SensorReading rows before a prediction can be made; this
raises ValueError otherwise.
"""

import os
import numpy as np
import pandas as pd
from datetime import datetime, timezone
from tensorflow import keras

SEQ_LEN = 60
N_FORWARD_PASSES = 100
MODEL_VERSION = "lstm_mc_dropout_v1"
MODEL_PATH = os.path.join(os.path.dirname(__file__), "lstm_spoilage_model_real.keras")

FEATURE_COLS = [
    "temperature_c", "humidity_pct", "light_lux", "co2_ppm",
    "temp_change_rate", "humidity_change_rate", "temp_moving_avg",
    "max_temp_exposure", "time_outside_safe_range_minutes",
    "cumulative_thermal_exposure", "delivery_delay_hours", "distance_remaining_km",
]

_model = None


def get_model():
    """Lazy-loads the Keras model once per process."""
    global _model
    if _model is None:
        _model = keras.models.load_model(MODEL_PATH)
    return _model


def build_feature_tensor(readings: list) -> np.ndarray:
    """
    readings: ordered list of SensorReading ORM objects for ONE
    shipment, oldest -> newest, exactly SEQ_LEN long.
    Returns shape (1, SEQ_LEN, len(FEATURE_COLS)).
    """
    if len(readings) != SEQ_LEN:
        raise ValueError(
            f"Expected exactly {SEQ_LEN} sensor readings, got {len(readings)}. "
            f"The model was trained on fixed-length {SEQ_LEN}-reading windows "
            f"per shipment; live prediction has the same constraint for now."
        )

    df = pd.DataFrame([{
        "temperature_c": r.temperature_c,
        "humidity_pct": r.humidity_pct,
        "light_lux": r.light_lux,
        "co2_ppm": r.co2_ppm,
    } for r in readings])

    df["temp_change_rate"] = df["temperature_c"].diff().fillna(0)
    df["humidity_change_rate"] = df["humidity_pct"].diff().fillna(0)
    df["temp_moving_avg"] = df["temperature_c"].rolling(window=5, min_periods=1).mean()
    df["max_temp_exposure"] = df["temperature_c"].cummax()
    df["time_outside_safe_range_minutes"] = (
        (df["temperature_c"] > 24).astype(int) * 10
    ).cumsum()
    df["cumulative_thermal_exposure"] = df["temperature_c"].cumsum()
    # Same placeholders used at training time
    df["delivery_delay_hours"] = 0.0
    df["distance_remaining_km"] = 0.0

    X = df[FEATURE_COLS].values.astype(np.float32)
    return X.reshape(1, SEQ_LEN, len(FEATURE_COLS))


def predict_with_uncertainty(model, X, n_passes=N_FORWARD_PASSES):
    preds = np.array([
        model(X, training=True).numpy().flatten()
        for _ in range(n_passes)
    ])
    return preds.mean(axis=0), preds.std(axis=0)


def predict_shipment(shipment_id: int, readings: list) -> dict:
    model = get_model()
    X = build_feature_tensor(readings)
    mean_pred, std_pred = predict_with_uncertainty(model, X)
    return {
        "shipment_id": int(shipment_id),
        "spoilage_risk": round(float(mean_pred[0]), 4),
        "uncertainty": round(float(std_pred[0]), 4),
        "model_version": MODEL_VERSION,
        "prediction_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }