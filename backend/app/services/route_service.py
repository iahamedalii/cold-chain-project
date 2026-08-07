import math
from app.models import Route
from app.routing.shipment_locations import get_current_location
from app.routing.graph_coordinates import get_all_node_coordinates
from app.routing.graph_network import build_network, get_cold_storage_nodes


def get_latest_route(shipment_id):
    return (
        Route.query.filter_by(shipment_id=shipment_id)
        .order_by(Route.created_at.desc())
        .first()
    )


def _haversine_km(lat1, lon1, lat2, lon2):
    """Great-circle distance between two lat/lng points, in km."""
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def get_nearby_facilities(shipment_id):
    """
    Returns cold-storage facilities from the routing graph, sorted by
    real-world (haversine) distance from the shipment's current graph
    node -- not the separate Warehouse table, which isn't wired to the
    simulated logistics graph and would give inconsistent positions
    versus the map.
    """
    current_node = get_current_location(shipment_id)
    node_coords = get_all_node_coordinates()
    current_pos = node_coords.get(current_node)
    if current_pos is None:
        return None

    graph = build_network()
    facilities = []
    for node_id in get_cold_storage_nodes(graph):
        pos = node_coords.get(node_id)
        if pos is None:
            continue
        distance = _haversine_km(current_pos["lat"], current_pos["lng"], pos["lat"], pos["lng"])
        facilities.append({
            "name": node_id,
            "lat": pos["lat"],
            "lng": pos["lng"],
            "distance_km": round(distance, 1),
        })
    facilities.sort(key=lambda f: f["distance_km"])
    return facilities