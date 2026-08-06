import math
from app.models import Route, SensorReading, Warehouse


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
    Returns None if the shipment has no GPS-tagged sensor reading yet,
    so the route layer can turn that into a 404 (same convention as
    get_latest_route above).
    """
    latest_reading = (
        SensorReading.query.filter_by(shipment_id=shipment_id)
        .order_by(SensorReading.timestamp.desc())
        .first()
    )
    if latest_reading is None or latest_reading.latitude is None or latest_reading.longitude is None:
        return None

    warehouses = Warehouse.query.filter_by(is_available=True).all()
    facilities = []
    for w in warehouses:
        if w.latitude is None or w.longitude is None:
            continue
        distance = _haversine_km(latest_reading.latitude, latest_reading.longitude, w.latitude, w.longitude)
        facilities.append({
            "name": w.name,
            "lat": w.latitude,
            "lng": w.longitude,
            "distance_km": round(distance, 1),
        })

    facilities.sort(key=lambda f: f["distance_km"])
    return facilities