from app.extensions import db


class SensorReading(db.Model):
    __tablename__ = "sensor_readings"

    reading_id = db.Column(db.Integer, primary_key=True)
    shipment_id = db.Column(db.Integer, db.ForeignKey("shipments.shipment_id"))
    sensor_id = db.Column(db.String(20))
    timestamp = db.Column(db.DateTime, nullable=False)
    temperature_c = db.Column(db.Float)
    humidity_pct = db.Column(db.Float)
    light_lux = db.Column(db.Float)
    co2_ppm = db.Column(db.Float)
    # Added in the frontend-integration addendum: GPS position at the time
    # of this reading. Nullable so existing rows (and any sensor that
    # doesn't report GPS) stay valid.
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)

    def to_dict(self):
        return {
            "reading_id": self.reading_id,
            "shipment_id": self.shipment_id,
            "sensor_id": self.sensor_id,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "temperature_c": self.temperature_c,
            "humidity_pct": self.humidity_pct,
            "light_lux": self.light_lux,
            "co2_ppm": self.co2_ppm,
            "latitude": self.latitude,
            "longitude": self.longitude,
        }