"""
demo_routing_engine.py

Manual smoke-test for Phase 7. Run directly:
    python demo_routing_engine.py

Exercises:
  1. Dijkstra vs A* on the same source/target -- confirms they find
     the same shortest distance (both optimal), and shows A*
     expanding fewer nodes (its practical advantage).
  2. The full REROUTE routing engine, finding the nearest cold
     storage facility from a truck's current location.
  3. The end-to-end pipeline: a HIGH-risk/LOW-uncertainty prediction
     flowing straight from decision_engine into the routing engine.
"""

from graph_network import build_network
from pathfinding import dijkstra, astar
from routing_engine import run_routing_engine
from route_repository import InMemoryRouteRepository
from thresholds import InMemoryThresholdProvider
from alert_repository import InMemoryAlertRepository
from shipment_pipeline import process_shipment


def demo_dijkstra_vs_astar():
    print("=== Dijkstra vs A*: Truck_1 -> ColdStorage_B ===")
    graph = build_network()

    d_path, d_distance, d_expanded = dijkstra(graph, "Truck_1", "ColdStorage_B")
    a_path, a_distance, a_expanded = astar(graph, "Truck_1", "ColdStorage_B")

    print(f"Dijkstra: path={d_path}")
    print(f"          distance={d_distance} km, nodes_expanded={d_expanded}")
    print(f"A*:       path={a_path}")
    print(f"          distance={a_distance} km, nodes_expanded={a_expanded}")

    assert d_distance == a_distance, "Both algorithms must find the same shortest distance"
    print("PASS: both algorithms agree on shortest distance")
    print(f"A* expanded {d_expanded - a_expanded} fewer node(s) than Dijkstra on this run\n")


def demo_routing_engine():
    print("=== Routing engine: nearest cold storage from Truck_2 ===")
    repo = InMemoryRouteRepository()

    result = run_routing_engine(
        shipment_id=1023,
        current_location="Truck_2",
        original_destination="Warehouse_C",
        route_repository=repo,
    )
    print(result)
    assert result["recommended_destination"].startswith("ColdStorage")
    print("PASS: routed to a cold-storage facility\n")


def demo_full_pipeline():
    print("=== Full pipeline: HIGH risk, LOW uncertainty prediction ===")
    tp = InMemoryThresholdProvider()
    alerts = InMemoryAlertRepository()
    routes = InMemoryRouteRepository()

    prediction = {
        "shipment_id": 2050,
        "spoilage_risk": 0.88,
        "uncertainty": 0.02,
        "model_version": "lstm_mc_dropout_v1",
        "prediction_timestamp": "2026-08-06T10:00:00Z",
    }

    result = process_shipment(
        prediction,
        cargo_type="frozen_food",
        current_location="Truck_1",
        original_destination="Warehouse_A",
        threshold_provider=tp,
        alert_repository=alerts,
        route_repository=routes,
    )

    print("Decision:", result["decision"])
    print("Routing: ", result["routing"])
    assert result["decision"]["action"] == "REROUTE"
    assert result["routing"] is not None
    print("PASS: REROUTE action correctly triggered the routing engine\n")


def demo_low_risk_no_routing():
    print("=== Full pipeline: LOW risk prediction (should NOT route) ===")
    tp = InMemoryThresholdProvider()
    alerts = InMemoryAlertRepository()
    routes = InMemoryRouteRepository()

    prediction = {
        "shipment_id": 2051,
        "spoilage_risk": 0.10,
        "uncertainty": 0.02,
        "model_version": "lstm_mc_dropout_v1",
        "prediction_timestamp": "2026-08-06T10:00:00Z",
    }

    result = process_shipment(
        prediction,
        cargo_type="frozen_food",
        current_location="Truck_1",
        original_destination="Warehouse_A",
        threshold_provider=tp,
        alert_repository=alerts,
        route_repository=routes,
    )

    print("Decision:", result["decision"])
    print("Routing: ", result["routing"])
    assert result["decision"]["action"] == "NORMAL"
    assert result["routing"] is None
    print("PASS: NORMAL action correctly did NOT trigger routing\n")


if __name__ == "__main__":
    demo_dijkstra_vs_astar()
    demo_routing_engine()
    demo_full_pipeline()
    demo_low_risk_no_routing()