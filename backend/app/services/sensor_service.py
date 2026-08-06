from app.extensions import db
from app.models import Shipment, SensorReading
from app.utils.time_utils import parse_timestamp


def get_or_create_shipment(shipment_id, cargo_type="unknown"):
    """
    There's no POST /api/shipments endpoint in the locked API surface —
    shipments are expected to already exist (seeded by Foundation, or via
    scripts/seed_db.py in this repo). To keep sensor ingestion resilient
    during development/demo, an unrecognized shipment_id gets a minimal
    placeholder row instead of a hard 404, so the simulator never breaks
    on an unseeded shipment. Swap this for a strict 404 once shipment
    creation is owned by a real endpoint elsewhere in the system.
    """
    shipment = Shipment.query.get(shipment_id)
    if shipment is None:
        shipment = Shipment(shipment_id=shipment_id, cargo_type=cargo_type, status="in_transit")
        db.session.add(shipment)
        db.session.commit()
    return shipment


def create_reading(payload):
    shipment_id = payload["shipment_id"]
    get_or_create_shipment(shipment_id, payload.get("cargo_type", "unknown"))

    reading = SensorReading(
        shipment_id=shipment_id,
        sensor_id=payload.get("sensor_id"),
        timestamp=parse_timestamp(payload.get("timestamp")),
        temperature_c=payload.get("temperature_c"),
        humidity_pct=payload.get("humidity_pct"),
        light_lux=payload.get("light_lux"),
        co2_ppm=payload.get("co2_ppm"),
        latitude=payload.get("latitude"),
        longitude=payload.get("longitude"),
    )
    db.session.add(reading)
    db.session.commit()
    return reading


def get_readings(shipment_id):
    return (
        SensorReading.query.filter_by(shipment_id=shipment_id)
        .order_by(SensorReading.timestamp)
        .all()
    )