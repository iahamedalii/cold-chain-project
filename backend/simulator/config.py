import os

API_BASE_URL = os.environ.get("SIMULATOR_API_BASE_URL", "http://localhost:5000/api")
SEND_INTERVAL_SECONDS = float(os.environ.get("SIMULATOR_INTERVAL_SECONDS", "1.5"))
DATASET_PATH = os.environ.get(
    "SIMULATOR_DATASET_PATH",
    os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "data", "processed", "shipment_sensor_data.csv",
    ),
)
