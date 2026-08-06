import json
from datetime import datetime
from app.extensions import db


class Route(db.Model):
    __tablename__ = "routes"

    route_id = db.Column(db.Integer, primary_key=True)
    shipment_id = db.Column(db.Integer, db.ForeignKey("shipments.shipment_id"))
    original_destination = db.Column(db.String(100))
    recommended_destination = db.Column(db.String(100))
    # Stored as TEXT in the locked schema, so we serialize the path list
    # to a JSON string on write and parse it back out on read.
    path = db.Column(db.Text)
    distance_km = db.Column(db.Float)
    estimated_arrival_minutes = db.Column(db.Integer)
    risk_reduction_pct = db.Column(db.Float)
    status = db.Column(db.String(20), default="proposed")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "shipment_id": self.shipment_id,
            "route_id": self.route_id,
            "original_destination": self.original_destination,
            "recommended_destination": self.recommended_destination,
            "path": json.loads(self.path) if self.path else [],
            "distance_km": self.distance_km,
            "estimated_arrival_minutes": self.estimated_arrival_minutes,
            "risk_reduction_pct": self.risk_reduction_pct,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
