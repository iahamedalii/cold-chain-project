import json
from app.extensions import db
from app.models import Prediction, Alert, Route, SensorReading, Shipment
from app.services.ml_mock_service import mock_predict_spoilage
from app.services.decision_mock_service import mock_decide
from app.services.routing_mock_service import mock_compute_route


def run_prediction_pipeline(shipment_id):
    """
    Orchestrates the full mocked pipeline behind POST /api/predict:
    ML prediction -> decision engine -> (conditionally) routing engine,
    persisting a row at each stage. Returns None if the shipment doesn't
    exist, so the route layer can turn that into a 404.

    This is a deliberate design choice: the endpoint list only exposes
    POST /api/predict (not separate /decide or /route triggers), so this
    single call has to drive the whole chain. When Members 1 and 2
    deliver real implementations, only the three mock_* calls below get
    swapped — this function's shape and the DB writes stay the same.
    """
    shipment = Shipment.query.get(shipment_id)
    if shipment is None:
        return None

    latest_reading = (
        SensorReading.query.filter_by(shipment_id=shipment_id)
        .order_by(SensorReading.timestamp.desc())
        .first()
    )

    # Step 1 — ML prediction (mocked until Member 1 delivers)
    prediction_data = mock_predict_spoilage(shipment_id, latest_reading)
    prediction = Prediction(
        shipment_id=shipment_id,
        spoilage_risk=prediction_data["spoilage_risk"],
        uncertainty=prediction_data["uncertainty"],
        model_version=prediction_data["model_version"],
    )
    db.session.add(prediction)
    db.session.commit()

    # Step 2 — Decision engine (mocked until Member 2 delivers)
    decision_data = mock_decide(shipment_id, prediction_data)
    alert = Alert(
        shipment_id=shipment_id,
        alert_type="SPOILAGE_RISK",
        risk_level=decision_data["risk_level"],
        uncertainty_level=decision_data["uncertainty_level"],
        action_taken=decision_data["action"],
    )
    db.session.add(alert)
    db.session.commit()

    # Step 3 — Routing engine, only triggered if the decision calls for it
    if decision_data["action"] == "REROUTE":
        route_data = mock_compute_route(shipment_id, shipment.destination_location)
        route = Route(
            shipment_id=shipment_id,
            original_destination=shipment.destination_location,
            recommended_destination=route_data["recommended_destination"],
            path=json.dumps(route_data["path"]),
            distance_km=route_data["distance_km"],
            estimated_arrival_minutes=route_data["estimated_arrival_minutes"],
            risk_reduction_pct=route_data["risk_reduction_pct"],
        )
        db.session.add(route)
        db.session.commit()

    return prediction.to_dict()


def get_predictions(shipment_id):
    return (
        Prediction.query.filter_by(shipment_id=shipment_id)
        .order_by(Prediction.prediction_timestamp.desc())
        .all()
    )


def get_prediction_history(shipment_id):
    predictions = (
        Prediction.query.filter_by(shipment_id=shipment_id)
        .order_by(Prediction.prediction_timestamp.asc())
        .all()
    )
    return [
        {
            "timestamp": p.prediction_timestamp.isoformat() if p.prediction_timestamp else None,
            "spoilage_risk": p.spoilage_risk,
            "uncertainty": p.uncertainty,
        }
        for p in predictions
    ]