from flask import Blueprint
from app.services import route_service
from app.utils.responses import success, error

routing_bp = Blueprint("routing_bp", __name__)


@routing_bp.route("/routes/<int:shipment_id>", methods=["GET"])
def get_route(shipment_id):
    route = route_service.get_latest_route(shipment_id)
    if route is None:
        return error(f"no route found for shipment {shipment_id}", 404)
    return success(route.to_dict(), 200)
