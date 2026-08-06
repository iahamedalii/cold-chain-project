from app.models import Alert


def get_all_alerts():
    return Alert.query.order_by(Alert.timestamp.desc()).all()
