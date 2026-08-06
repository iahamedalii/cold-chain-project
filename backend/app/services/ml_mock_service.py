import random
from datetime import datetime, timezone

SAFE_TEMP_C = 4.0  # typical upper safe bound for many chilled perishables


def mock_predict_spoilage(shipment_id, latest_reading=None):
    """
    Stands in for Member 1's LSTM + MC Dropout model. Returns the exact
    ML contract shape. When Member 1 delivers, only this function's BODY
    gets replaced with a real model call — prediction_service and the
    routes calling it never need to change.

    Loosely reacts to the latest real sensor reading (instead of pure
    random noise) so local testing behaves the way the real model would:
    temperature above SAFE_TEMP_C pushes risk up.
    """
    if latest_reading and latest_reading.temperature_c is not None:
        temp_excess = max(0.0, latest_reading.temperature_c - SAFE_TEMP_C)
        risk = min(0.97, 0.05 + temp_excess * 0.09)
        uncertainty = round(random.uniform(0.02, 0.08), 3)
    else:
        risk = round(random.uniform(0.05, 0.25), 3)
        uncertainty = round(random.uniform(0.05, 0.15), 3)

    return {
        "shipment_id": shipment_id,
        "spoilage_risk": round(risk, 3),
        "uncertainty": uncertainty,
        "model_version": "lstm_mc_dropout_v1_mock",
        "prediction_timestamp": datetime.now(timezone.utc).isoformat(),
    }
