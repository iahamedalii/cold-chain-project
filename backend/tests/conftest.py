import pytest
from app import create_app
from app.config.config import TestConfig
from app.extensions import db as _db
from app.models import Shipment


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        _db.create_all()
        _db.session.add(Shipment(
            shipment_id=1023, cargo_type="dairy",
            source_location="Farm_Depot_1", destination_location="Warehouse_A",
        ))
        _db.session.commit()
        yield app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()
