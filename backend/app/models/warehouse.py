from app.extensions import db


class Warehouse(db.Model):
    __tablename__ = "warehouses"

    warehouse_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    storage_capacity = db.Column(db.Integer)
    is_available = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            "warehouse_id": self.warehouse_id,
            "name": self.name,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "storage_capacity": self.storage_capacity,
            "is_available": self.is_available,
        }
