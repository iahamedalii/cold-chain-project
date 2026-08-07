"""
shipment_locations.py

KNOWN LIMITATION: shipments don't carry a real GPS-derived graph
position yet. Each shipment is pinned to one of the two
TRUCK_LOCATION nodes, consistently, so the map, the routing engine,
and sensor-data coordinates all agree on where a shipment "is".
"""
SHIPMENT_CURRENT_LOCATION = {
    1023: "Truck_1",
    1024: "Truck_2",
    1025: "Truck_2",
}
DEFAULT_LOCATION = "Truck_1"


def get_current_location(shipment_id: int) -> str:
    return SHIPMENT_CURRENT_LOCATION.get(shipment_id, DEFAULT_LOCATION)
