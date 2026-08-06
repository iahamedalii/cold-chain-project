"""
Run this once against a fresh DB to create a few known shipments and
warehouses to test against (matching the shipment_id used in the
contract examples, e.g. 1023).

Windows / any OS, from the backend/ folder with your venv active:
    python scripts/seed_db.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.extensions import db
from app.models import Shipment, Warehouse

app = create_app()

SHIPMENTS = [
    {"shipment_id": 1023, "cargo_type": "dairy", "source_location": "Farm_Depot_1",
     "destination_location": "Warehouse_A", "status": "in_transit"},
    {"shipment_id": 1024, "cargo_type": "seafood", "source_location": "Port_Depot_2",
     "destination_location": "Warehouse_C", "status": "in_transit"},
    {"shipment_id": 1025, "cargo_type": "produce", "source_location": "Farm_Depot_3",
     "destination_location": "Warehouse_A", "status": "in_transit"},
]

WAREHOUSES = [
    {"name": "Warehouse_A", "latitude": 12.9716, "longitude": 77.5946, "storage_capacity": 5000, "is_available": True},
    {"name": "ColdStorage_B", "latitude": 12.9352, "longitude": 77.6146, "storage_capacity": 3000, "is_available": True},
    {"name": "ColdStorage_C", "latitude": 13.0358, "longitude": 77.5970, "storage_capacity": 2500, "is_available": True},
    {"name": "ColdStorage_D", "latitude": 12.9081, "longitude": 77.6476, "storage_capacity": 4000, "is_available": True},
]

with app.app_context():
    for s in SHIPMENTS:
        if Shipment.query.get(s["shipment_id"]) is None:
            db.session.add(Shipment(**s))

    for w in WAREHOUSES:
        if Warehouse.query.filter_by(name=w["name"]).first() is None:
            db.session.add(Warehouse(**w))

    db.session.commit()
    print(f"Seeded {len(SHIPMENTS)} shipments and {len(WAREHOUSES)} warehouses.")
