from flask import Blueprint
from app.services import shipment_service
from app.utils.responses import success

shipment_bp = Blueprint("shipment_bp", __name__)


@shipment_bp.route("/shipments", methods=["GET"])
def get_shipments():
    shipments = shipment_service.get_active_shipments()
    return success(shipments, 200)