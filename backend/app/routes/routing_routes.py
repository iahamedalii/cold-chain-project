from flask import Blueprint
from app.services import route_service
from app.routing.planned_path import get_planned_path
from app.models import Shipment
from app.utils.responses import success, error

routing_bp = Blueprint("routing_bp", __name__)


@routing_bp.route("/routes/<int:shipment_id>", methods=["GET"])
def get_route(shipment_id):
    route = route_service.get_latest_route(shipment_id)
    if route is None:
        return error(f"no route found for shipment {shipment_id}", 404)
    return success(route.to_dict(), 200)


@routing_bp.route("/routes/<int:shipment_id>/nearby-facilities", methods=["GET"])
def get_nearby_facilities(shipment_id):
    facilities = route_service.get_nearby_facilities(shipment_id)
    if facilities is None:
        return error(f"no location data available for shipment {shipment_id}", 404)
    return success(facilities, 200)


@routing_bp.route("/routes/<int:shipment_id>/planned-path", methods=["GET"])
def get_planned_path_route(shipment_id):
    shipment = Shipment.query.get(shipment_id)
    if shipment is None or not shipment.destination_location:
        return error(f"no destination on record for shipment {shipment_id}", 404)
    result = get_planned_path(shipment_id, shipment.destination_location)
    if result is None:
        return error(f"no path found for shipment {shipment_id}", 404)
    return success(result, 200)