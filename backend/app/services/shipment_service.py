from app.models import Shipment, SensorReading, Alert
from app.routing.shipment_locations import get_current_location
from app.routing.graph_coordinates import get_all_node_coordinates

_node_coords = None


def _get_node_coords():
    global _node_coords
    if _node_coords is None:
        _node_coords = get_all_node_coordinates()
    return _node_coords


def get_active_shipments():
    """
    Powers GET /api/shipments -- the Monitoring dashboard's fleet list.
    For each shipment, pulls its single latest sensor reading (same
    source as current_temperature/current_humidity) so those fields
    reflect one consistent snapshot in time.

    location.lat/lng comes from the shipment's current graph node
    (see shipment_locations.py) rather than the sensor reading's own
    lat/lng, which the simulator doesn't populate. This is what lets
    the map plot every shipment's real position, not just ones with
    an active reroute.
    """
    shipments = Shipment.query.all()
    node_coords = _get_node_coords()
    result = []
    for shipment in shipments:
        latest_reading = (
            SensorReading.query.filter_by(shipment_id=shipment.shipment_id)
            .order_by(SensorReading.timestamp.desc())
            .first()
        )
        last_update = None
        current_temperature = None
        current_humidity = None
        if latest_reading is not None:
            last_update = latest_reading.timestamp.isoformat() if latest_reading.timestamp else None
            current_temperature = latest_reading.temperature_c
            current_humidity = latest_reading.humidity_pct

        current_node = get_current_location(shipment.shipment_id)
        node_pos = node_coords.get(current_node, {})
        location = {
            "lat": node_pos.get("lat"),
            "lng": node_pos.get("lng"),
            "name": f"Near {current_node}, en route to {shipment.destination_location}" if shipment.destination_location else f"Near {current_node}",
        }

        result.append({
            "shipment_id": shipment.shipment_id,
            "cargo_type": shipment.cargo_type,
            "status": shipment.status.upper() if shipment.status else None,
            "source_location": shipment.source_location,
            "destination_location": shipment.destination_location,
            "current_temperature": current_temperature,
            "current_humidity": current_humidity,
            "location": location,
            "last_update": last_update,
        })
    return result