"""
shipment_pipeline.py

Wires Phase 6 (decision engine) to Phase 7 (routing engine): a
prediction comes in, the decision engine classifies it, and if the
action is REROUTE, the routing engine is triggered automatically.

This is the function the Flask API layer should call for a full
end-to-end decision+routing result.
"""

from decision_engine import run_decision_engine
from routing_engine import run_routing_engine
from thresholds import ThresholdProvider
from alert_repository import AlertRepository
from route_repository import RouteRepository


def process_shipment(
    prediction: dict,
    cargo_type: str,
    current_location: str,
    original_destination: str,
    threshold_provider: ThresholdProvider,
    alert_repository: AlertRepository,
    route_repository: RouteRepository,
) -> dict:
    """
    Full pipeline: prediction -> decision -> (conditionally) routing.

    Returns a dict with:
      "decision": the Phase 6 contract dict
      "routing":  the Phase 7 contract dict, or None if the action
                  wasn't REROUTE
    """
    decision = run_decision_engine(
        prediction, cargo_type, threshold_provider, alert_repository
    )

    routing = None
    if decision["action"] == "REROUTE":
        routing = run_routing_engine(
            shipment_id=prediction["shipment_id"],
            current_location=current_location,
            original_destination=original_destination,
            route_repository=route_repository,
        )

    return {"decision": decision, "routing": routing}