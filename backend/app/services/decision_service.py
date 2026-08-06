from app.models import Alert


def get_latest_decision(shipment_id):
    """
    There's no separate `decisions` table in the locked schema — decision
    fields (risk_level, uncertainty_level, action_taken) live directly on
    `alerts`. So a "decision" for a shipment is just its most recent
    alert row, reshaped into the decision contract via Alert.to_decision_dict().
    """
    return (
        Alert.query.filter_by(shipment_id=shipment_id)
        .order_by(Alert.timestamp.desc())
        .first()
    )
