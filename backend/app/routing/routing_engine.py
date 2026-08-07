"""
routing_engine.py

Phase 7 -- Graph-Based Routing Engine.

Wires the Phase 6 Decision Engine's REROUTE action to actual
pathfinding: finds the nearest cold-storage facility (by real road
distance, not straight-line) from the shipment's current location,
and returns the exact routing contract shape:

    {"shipment_id": 1023, "route_id": 12,
     "original_destination": "Warehouse_A",
     "recommended_destination": "ColdStorage_B",
     "path": ["Node_1", "Node_4", "Node_9"], "distance_km": 42.5,
     "estimated_arrival_minutes": 55, "risk_reduction_pct": 30}

DEFAULT ALGORITHM: A*, not Dijkstra. We always route toward a known
target type (a cold-storage node) -- exactly where A*'s
heuristic-guided search beats Dijkstra's undirected expansion.
Dijkstra remains available (and is used as the correctness baseline
in demo_routing_engine.py) -- the two are proven to agree on total
distance for every test case, since A* with an admissible heuristic
is guaranteed optimal, same as Dijkstra.
"""

from app.routing.graph_network import build_network, get_cold_storage_nodes
from app.routing.pathfinding import dijkstra, astar, path_time_minutes
from app.routing.route_repository import RouteRepository


def _estimate_risk_reduction_pct(cooling_quality: float) -> float:
    """
    Simplified, simulated relationship: a cold storage facility's
    cooling_quality (0-1, set in graph_network.py) determines how
    much it reduces spoilage risk once cargo arrives there.

    PLACEHOLDER FORMULA -- a real risk_reduction_pct would come from
    domain modeling (e.g. correlating facility temperature logs with
    historical spoilage outcomes), which is out of scope for this
    phase. Documented here so it's easy to replace later without
    touching the rest of the routing engine.
    """
    return round(cooling_quality * 40, 1)


def run_routing_engine(
    shipment_id: int,
    current_location: str,
    original_destination: str,
    route_repository: RouteRepository,
    graph=None,
    algorithm: str = "astar",
) -> dict:
    """
    Finds the nearest cold-storage facility from current_location and
    returns the routing contract dict.

    graph defaults to the module-level simulated network if not
    passed in -- overridable for testing with a custom graph.
    algorithm: "astar" (default) or "dijkstra".
    """
    if graph is None:
        graph = build_network()

    pathfinder = astar if algorithm == "astar" else dijkstra

    best = None  # (destination, path, distance_km)
    for destination in get_cold_storage_nodes(graph):
        path, distance_km, _ = pathfinder(graph, current_location, destination)
        if path is None:
            continue  # unreachable from current_location, skip
        if best is None or distance_km < best[2]:
            best = (destination, path, distance_km)

    if best is None:
        raise ValueError(
            f"No cold-storage facility is reachable from {current_location}"
        )

    recommended_destination, path, distance_km = best
    estimated_arrival_minutes = path_time_minutes(graph, path)
    cooling_quality = graph.nodes[recommended_destination]["cooling_quality"]
    risk_reduction_pct = _estimate_risk_reduction_pct(cooling_quality)

    route_id = route_repository.create_route(
        shipment_id=shipment_id,
        original_destination=original_destination,
        recommended_destination=recommended_destination,
        path=path,
        distance_km=distance_km,
        estimated_arrival_minutes=estimated_arrival_minutes,
        risk_reduction_pct=risk_reduction_pct,
    )

    return {
        "shipment_id": shipment_id,
        "route_id": route_id,
        "original_destination": original_destination,
        "recommended_destination": recommended_destination,
        "path": path,
        "distance_km": distance_km,
        "estimated_arrival_minutes": estimated_arrival_minutes,
        "risk_reduction_pct": risk_reduction_pct,
    }
