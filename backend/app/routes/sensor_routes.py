from flask import Blueprint, request
from app.services import sensor_service
from app.utils.responses import success, error
from app.utils.validators import require_fields

sensor_bp = Blueprint("sensor_bp", __name__)

REQUIRED_FIELDS = ["shipment_id", "sensor_id", "timestamp", "temperature_c"]


@sensor_bp.route("/sensor-data", methods=["POST"])
def post_sensor_data():
    payload = request.get_json(silent=True)
    missing = require_fields(payload, REQUIRED_FIELDS)
    if missing:
        return error(f"missing required fields: {', '.join(missing)}", 400)
    try:
        reading = sensor_service.create_reading(payload)
    except Exception as e:
        return error(f"failed to store sensor reading: {str(e)}", 500)
    return success(reading.to_dict(), 201)


@sensor_bp.route("/sensor-data/<int:shipment_id>", methods=["GET"])
def get_sensor_data(shipment_id):
    readings = sensor_service.get_readings(shipment_id)
    return success([r.to_dict() for r in readings], 200)
