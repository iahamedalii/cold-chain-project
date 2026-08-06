# Importing every model here means `from app import models` (in the app
# factory) registers all six tables with SQLAlchemy's metadata in one go —
# routes/services can then just `from app.models import Shipment` etc.
from app.models.shipment import Shipment
from app.models.sensor_reading import SensorReading
from app.models.prediction import Prediction
from app.models.warehouse import Warehouse
from app.models.route import Route
from app.models.alert import Alert
