from datetime import datetime
from app.extensions import db


class Prediction(db.Model):
    __tablename__ = "predictions"

    prediction_id = db.Column(db.Integer, primary_key=True)
    shipment_id = db.Column(db.Integer, db.ForeignKey("shipments.shipment_id"))
    spoilage_risk = db.Column(db.Float)
    uncertainty = db.Column(db.Float)
    model_version = db.Column(db.String(50))
    prediction_timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "shipment_id": self.shipment_id,
            "spoilage_risk": self.spoilage_risk,
            "uncertainty": self.uncertainty,
            "model_version": self.model_version,
            "prediction_timestamp": self.prediction_timestamp.isoformat() if self.prediction_timestamp else None,
        }
