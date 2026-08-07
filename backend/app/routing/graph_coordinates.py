"""
graph_coordinates.py

Converts graph_network.py's simulated km-grid coordinates into real
lat/lng, anchored near Bengaluru, so all 15 nodes plot correctly on
a real map without a hand-maintained lookup table.

Simple equirectangular approximation -- fine for regional
visualization, not for real navigation.
"""
import math
from app.routing.graph_network import build_network

ANCHOR_LAT = 12.9716
ANCHOR_LNG = 77.5946
KM_PER_DEG_LAT = 111.0
KM_PER_DEG_LNG = 111.0 * math.cos(math.radians(ANCHOR_LAT))


def node_to_latlng(x_km, y_km):
    lat = ANCHOR_LAT + (y_km / KM_PER_DEG_LAT)
    lng = ANCHOR_LNG + (x_km / KM_PER_DEG_LNG)
    return round(lat, 6), round(lng, 6)


def get_all_node_coordinates():
    graph = build_network()
    result = {}
    for node_id, data in graph.nodes(data=True):
        x, y = data["pos"]
        lat, lng = node_to_latlng(x, y)
        result[node_id] = {"lat": lat, "lng": lng, "type": data["type"]}
    return result
