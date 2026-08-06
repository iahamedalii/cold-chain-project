from datetime import datetime, timezone


def _risk_level(risk):
    if risk >= 0.7:
        return "HIGH"
    if risk >= 0.35:
        return "MEDIUM"
    return "LOW"


def _uncertainty_level(uncertainty):
    if uncertainty >= 0.15:
        return "HIGH"
    if uncertainty >= 0.07:
        return "MEDIUM"
    return "LOW"


def mock_decide(shipment_id, prediction_data):
    """
    Stands in for Member 2's decision engine.

    Uncertainty-aware logic, matching the project's core idea: a HIGH-risk
    prediction the model is also HIGHLY uncertain about is escalated to
    ALERT rather than REROUTE — rerouting a truck on a shaky reading is
    costly if it turns out to be wrong, so the engine is conservative
    exactly when confidence is low.
    """
    risk_level = _risk_level(prediction_data["spoilage_risk"])
    uncertainty_level = _uncertainty_level(prediction_data["uncertainty"])

    if risk_level == "HIGH" and uncertainty_level != "HIGH":
        action = "REROUTE"
    elif risk_level in ("HIGH", "MEDIUM"):
        action = "ALERT"
    else:
        action = "MONITOR"

    return {
        "shipment_id": shipment_id,
        "risk_level": risk_level,
        "uncertainty_level": uncertainty_level,
        "action": action,
        "decision_timestamp": datetime.now(timezone.utc).isoformat(),
    }
