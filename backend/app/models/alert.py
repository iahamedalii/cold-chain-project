from datetime import datetime
from app.extensions import db


class Alert(db.Model):
    __tablename__ = "alerts"

    alert_id = db.Column(db.Integer, primary_key=True)
    shipment_id = db.Column(db.Integer, db.ForeignKey("shipments.shipment_id"))
    alert_type = db.Column(db.String(20))
    risk_level = db.Column(db.String(10))
    uncertainty_level = db.Column(db.String(10))
    action_taken = db.Column(db.String(20))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "alert_id": self.alert_id,
            "shipment_id": self.shipment_id,
            "alert_type": self.alert_type,
            "risk_level": self.risk_level,
            "uncertainty_level": self.uncertainty_level,
            "action_taken": self.action_taken,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }

    def to_decision_dict(self):
        """Formats this alert row as the Decision Engine contract shape
        (GET /api/decisions/<id> reads decisions off the alerts table —
        see README for why there's no separate `decisions` table)."""
        return {
            "shipment_id": self.shipment_id,
            "risk_level": self.risk_level,
            "uncertainty_level": self.uncertainty_level,
            "action": self.action_taken,
            "alert_id": self.alert_id,
            "decision_timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }
