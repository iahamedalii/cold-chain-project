from app.models import Shipment, SensorReading, Alert


def get_active_shipments():
    """
    Powers GET /api/shipments — the Monitoring dashboard's fleet list.
    For each shipment, pulls its single latest sensor reading (same
    source as current_temperature/current_humidity/location) so every
    field reflects one consistent snapshot in time, not readings from
    different moments mixed together.
    """
    shipments = Shipment.query.all()
    result = []

    for shipment in shipments:
        latest_reading = (
            SensorReading.query.filter_by(shipment_id=shipment.shipment_id)
            .order_by(SensorReading.timestamp.desc())
            .first()
        )

        location = None
        last_update = None
        current_temperature = None
        current_humidity = None

        if latest_reading is not None:
            last_update = latest_reading.timestamp.isoformat() if latest_reading.timestamp else None
            current_temperature = latest_reading.temperature_c
            current_humidity = latest_reading.humidity_pct
            # Note: the addendum's sample showed a descriptive name like
            # "Near Node_4" (a routing-graph node) — that only exists
            # once a route has actually been computed for this shipment.
            # Absent that, "en route to <destination>" is the honest
            # equivalent with data we always have.
            location = {
                "lat": latest_reading.latitude,
                "lng": latest_reading.longitude,
                "name": f"En route to {shipment.destination_location}" if shipment.destination_location else None,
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


