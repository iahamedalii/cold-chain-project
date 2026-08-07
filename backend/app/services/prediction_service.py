import json
from app.extensions import db
from app.models import Prediction, Alert, Route, SensorReading, Shipment
from app.ml.inference import predict_shipment, SEQ_LEN
from app.routing.shipment_pipeline import process_shipment
from app.routing.thresholds import InMemoryThresholdProvider
from app.routing.alert_repository import AlertRepository
from app.routing.route_repository import RouteRepository

_threshold_provider = InMemoryThresholdProvider()

# Default source node for routing until shipments carry a real graph
# location. See graph_network.py -- TRUCK_LOCATION nodes are the only
# valid "in transit" starting points in the simulated network.
# KNOWN LIMITATION: hardcoded pending a real location -> graph-node mapping.
DEFAULT_CURRENT_LOCATION = "Truck_1"


class DBAlertRepository(AlertRepository):
    def create_alert(self, shipment_id, risk_level, uncertainty_level, action, decision_timestamp):
        alert = Alert(
            shipment_id=shipment_id,
            alert_type="SPOILAGE_RISK",
            risk_level=risk_level,
            uncertainty_level=uncertainty_level,
            action_taken=action,
        )
        db.session.add(alert)
        db.session.commit()
        return alert.alert_id


class DBRouteRepository(RouteRepository):
    def create_route(self, shipment_id, original_destination, recommended_destination,
                      path, distance_km, estimated_arrival_minutes, risk_reduction_pct):
        route = Route(
            shipment_id=shipment_id,
            original_destination=original_destination,
            recommended_destination=recommended_destination,
            path=json.dumps(path),
            distance_km=distance_km,
            estimated_arrival_minutes=estimated_arrival_minutes,
            risk_reduction_pct=risk_reduction_pct,
        )
        db.session.add(route)
        db.session.commit()
        return route.route_id


def run_prediction_pipeline(shipment_id):
    shipment = Shipment.query.get(shipment_id)
    if shipment is None:
        return None

    # Step 1 -- ML prediction (real LSTM + MC Dropout)
    recent_readings = (
        SensorReading.query.filter_by(shipment_id=shipment_id)
        .order_by(SensorReading.timestamp.desc())
        .limit(SEQ_LEN)
        .all()
    )
    recent_readings.reverse()  # oldest -> newest, matching training order

    prediction_data = predict_shipment(shipment_id, recent_readings)
    prediction = Prediction(
        shipment_id=shipment_id,
        spoilage_risk=prediction_data["spoilage_risk"],
        uncertainty=prediction_data["uncertainty"],
        model_version=prediction_data["model_version"],
    )
    db.session.add(prediction)
    db.session.commit()

    # Step 2 + 3 -- Decision engine, then (conditionally) routing engine
    process_shipment(
        prediction=prediction_data,
        cargo_type=shipment.cargo_type,
        current_location=DEFAULT_CURRENT_LOCATION,
        original_destination=shipment.destination_location,
        threshold_provider=_threshold_provider,
        alert_repository=DBAlertRepository(),
        route_repository=DBRouteRepository(),
    )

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