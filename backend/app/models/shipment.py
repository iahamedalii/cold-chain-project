from datetime import datetime
from app.extensions import db


class Shipment(db.Model):
    __tablename__ = "shipments"

    shipment_id = db.Column(db.Integer, primary_key=True)
    cargo_type = db.Column(db.String(50), nullable=False)
    source_location = db.Column(db.String(100))
    destination_location = db.Column(db.String(100))
    status = db.Column(db.String(20), default="in_transit")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    sensor_readings = db.relationship("SensorReading", backref="shipment", lazy=True)
    predictions = db.relationship("Prediction", backref="shipment", lazy=True)
    routes = db.relationship("Route", backref="shipment", lazy=True)
    alerts = db.relationship("Alert", backref="shipment", lazy=True)

    def to_dict(self):
        return {
            "shipment_id": self.shipment_id,
            "cargo_type": self.cargo_type,
            "source_location": self.source_location,
            "destination_location": self.destination_location,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
