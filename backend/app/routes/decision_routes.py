from flask import Blueprint
from app.services import decision_service
from app.utils.responses import success, error

decision_bp = Blueprint("decision_bp", __name__)


@decision_bp.route("/decisions/<int:shipment_id>", methods=["GET"])
def get_decision(shipment_id):
    alert = decision_service.get_latest_decision(shipment_id)
    if alert is None:
        return error(f"no decision found for shipment {shipment_id}", 404)
    return success(alert.to_decision_dict(), 200)
