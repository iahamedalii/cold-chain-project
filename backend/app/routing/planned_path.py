"""
planned_path.py

Computes the shipment's normal (non-reroute) road path from its
current graph node to its planned destination, using the same A*
pathfinder as the real routing engine. Not persisted as a Route row --
this represents "what the trip looks like" as background context,
not a system decision.
"""
from app.routing.graph_network import build_network
from app.routing.pathfinding import astar, path_time_minutes
from app.routing.shipment_locations import get_current_location


def get_planned_path(shipment_id: int, destination: str) -> dict | None:
    current_node = get_current_location(shipment_id)
    graph = build_network()

    if current_node not in graph or destination not in graph:
        return None

    path, distance_km, _ = astar(graph, current_node, destination)
    if path is None:
        return None

    return {
        "shipment_id": shipment_id,
        "current_location": current_node,
        "destination": destination,
        "path": path,
        "distance_km": distance_km,
        "estimated_arrival_minutes": path_time_minutes(graph, path),
    }
