import random

_COLD_STORAGE_OPTIONS = ["ColdStorage_B", "ColdStorage_C", "ColdStorage_D"]
_ROUTE_NODES = ["Node_1", "Node_2", "Node_3", "Node_4", "Node_5", "Node_6", "Node_7", "Node_8", "Node_9"]


def mock_compute_route(shipment_id, original_destination):
    """
    Stands in for Member 2's Dijkstra/A* routing engine. Picks a
    plausible alternate cold-storage destination and a short path of
    graph nodes, with distance/time/risk-reduction figures in realistic
    ranges for a regional cold-chain network.
    """
    recommended = random.choice(_COLD_STORAGE_OPTIONS)
    path = ["Node_1"] + random.sample(_ROUTE_NODES[1:], k=2) + [random.choice(_ROUTE_NODES)]
    distance_km = round(random.uniform(15.0, 80.0), 1)
    avg_speed_kmh = 45  # regional truck average, including stops
    estimated_arrival_minutes = int((distance_km / avg_speed_kmh) * 60)
    risk_reduction_pct = round(random.uniform(15.0, 45.0), 1)

    return {
        "shipment_id": shipment_id,
        "original_destination": original_destination,
        "recommended_destination": recommended,
        "path": path,
        "distance_km": distance_km,
        "estimated_arrival_minutes": estimated_arrival_minutes,
        "risk_reduction_pct": risk_reduction_pct,
    }
