from flask import Blueprint, request
from app.services import prediction_service
from app.utils.responses import success, error

prediction_bp = Blueprint("prediction_bp", __name__)


@prediction_bp.route("/predict", methods=["POST"])
def post_predict():
    payload = request.get_json(silent=True) or {}
    shipment_id = payload.get("shipment_id")
    if shipment_id is None:
        return error("missing required field: shipment_id", 400)

    result = prediction_service.run_prediction_pipeline(shipment_id)
    if result is None:
        return error(f"shipment {shipment_id} not found", 404)
    return success(result, 201)


@prediction_bp.route("/predictions/<int:shipment_id>", methods=["GET"])
def get_predictions(shipment_id):
    predictions = prediction_service.get_predictions(shipment_id)
    return success([p.to_dict() for p in predictions], 200)

@prediction_bp.route("/predictions/<int:shipment_id>/history", methods=["GET"])
def get_prediction_history(shipment_id):
    history = prediction_service.get_prediction_history(shipment_id)
    return success(history, 200)
