"""
graph_network.py

Phase 7 -- builds the simulated regional cold-chain logistics network
as a NetworkX graph.

DESIGN RATIONALE
-----------------
Real road-network data (e.g. OpenStreetMap) doesn't exist for this
project, so we simulate a realistic regional network: 15 nodes across
five types, laid out on a 2D coordinate grid (representing kilometers).
Coordinates let us:
  1. Compute realistic edge distances (Euclidean distance between
     connected nodes) instead of picking arbitrary weight numbers.
  2. Give A* a real straight-line-distance heuristic to work with.

Node types:
  - TRUCK_LOCATION       : a shipment currently in transit (the
                            source of a reroute decision)
  - WAREHOUSE             : general storage, no active cooling
  - COLD_STORAGE          : refrigerated storage -- the destination
                            type a REROUTE action sends cargo to
  - DISTRIBUTION_CENTER   : routing hub between warehouses/storage
                            and final destinations
  - DESTINATION           : final delivery point (retail, hospital)

The network is deliberately SPARSE -- not every node connects to
every other node. This mirrors a real road network (you pass through
intermediate hubs, you don't fly point-to-point), and it's also what
makes Dijkstra/A* meaningful in the first place: a complete graph
makes "shortest path" trivial (just take the direct edge).

Edge weights:
  - distance_km : Euclidean distance between node coordinates,
                   rounded to 1 decimal place.
  - time_min    : derived from distance_km assuming an average
                   regional trucking speed of 50 km/h. Simplified --
                   real travel time would factor in road type and
                   traffic -- documented here as a known limitation.
"""

import math
import networkx as nx

AVG_SPEED_KMPH = 50.0

# (node_id, type, x_km, y_km, cooling_quality)
# cooling_quality (0-1) is only meaningful for COLD_STORAGE nodes: how
# effective that facility is at reducing spoilage risk once cargo
# arrives. Used later by routing_engine.py to estimate
# risk_reduction_pct in the routing contract output.
NODES = [
    ("Truck_1", "TRUCK_LOCATION", 10, 50, None),
    ("Truck_2", "TRUCK_LOCATION", 70, 20, None),
    ("Warehouse_A", "WAREHOUSE", 20, 60, None),
    ("Warehouse_B", "WAREHOUSE", 50, 70, None),
    ("Warehouse_C", "WAREHOUSE", 80, 60, None),
    ("ColdStorage_A", "COLD_STORAGE", 30, 40, 0.75),
    ("ColdStorage_B", "COLD_STORAGE", 60, 50, 0.90),
    ("ColdStorage_C", "COLD_STORAGE", 85, 35, 0.65),
    ("DistCenter_A", "DISTRIBUTION_CENTER", 15, 25, None),
    ("DistCenter_B", "DISTRIBUTION_CENTER", 45, 30, None),
    ("DistCenter_C", "DISTRIBUTION_CENTER", 75, 15, None),
    ("Destination_A", "DESTINATION", 5, 10, None),
    ("Destination_B", "DESTINATION", 40, 5, None),
    ("Destination_C", "DESTINATION", 65, 75, None),
    ("Destination_D", "DESTINATION", 90, 80, None),
]

# Which nodes have a road directly connecting them -- the "regional
# road network". Deliberately irregular, not a grid or complete
# graph, to mimic real geography.
EDGES = [
    ("Truck_1", "Warehouse_A"),
    ("Truck_1", "ColdStorage_A"),
    ("Truck_1", "DistCenter_A"),
    ("Truck_2", "ColdStorage_C"),
    ("Truck_2", "DistCenter_C"),
    ("Truck_2", "Warehouse_C"),
    ("Warehouse_A", "ColdStorage_A"),
    ("Warehouse_A", "Warehouse_B"),
    ("Warehouse_B", "ColdStorage_B"),
    ("Warehouse_B", "Warehouse_C"),
    ("Warehouse_B", "Destination_C"),
    ("Warehouse_C", "ColdStorage_C"),
    ("Warehouse_C", "Destination_D"),
    ("ColdStorage_A", "DistCenter_A"),
    ("ColdStorage_A", "DistCenter_B"),
    ("ColdStorage_B", "DistCenter_B"),
    ("ColdStorage_B", "ColdStorage_C"),
    ("ColdStorage_B", "Destination_C"),
    ("ColdStorage_C", "DistCenter_C"),
    ("DistCenter_A", "Destination_A"),
    ("DistCenter_A", "DistCenter_B"),
    ("DistCenter_B", "Destination_B"),
    ("DistCenter_B", "DistCenter_C"),
    ("DistCenter_C", "Destination_B"),
]


def build_network() -> nx.Graph:
    """
    Builds and returns the simulated logistics network as an
    undirected, weighted NetworkX graph. Roads are treated as
    bidirectional -- a reasonable simplification for this project.
    """
    graph = nx.Graph()
    positions = {}

    for node_id, node_type, x, y, cooling_quality in NODES:
        graph.add_node(
            node_id,
            type=node_type,
            pos=(x, y),
            cooling_quality=cooling_quality,
        )
        positions[node_id] = (x, y)

    for node_a, node_b in EDGES:
        distance_km = round(math.dist(positions[node_a], positions[node_b]), 1)
        time_min = round(distance_km / AVG_SPEED_KMPH * 60, 1)
        graph.add_edge(node_a, node_b, distance_km=distance_km, time_min=time_min)

    return graph


def get_cold_storage_nodes(graph: nx.Graph) -> list:
    """Returns all COLD_STORAGE node ids -- candidate REROUTE
    destinations."""
    return [
        node_id
        for node_id, data in graph.nodes(data=True)
        if data["type"] == "COLD_STORAGE"
    ]