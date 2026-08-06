from flask import Blueprint
from app.services import alert_service
from app.utils.responses import success

alert_bp = Blueprint("alert_bp", __name__)


@alert_bp.route("/alerts", methods=["GET"])
def get_alerts():
    alerts = alert_service.get_all_alerts()
    return success([a.to_dict() for a in alerts], 200)
