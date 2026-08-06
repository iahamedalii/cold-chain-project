def test_post_sensor_data_success(client):
    payload = {
        "shipment_id": 1023,
        "sensor_id": "S1",
        "timestamp": "2026-08-04T10:00:00Z",
        "temperature_c": 5.2,
        "humidity_pct": 60.0,
        "light_lux": 100.0,
        "co2_ppm": 400.0,
    }
    resp = client.post("/api/sensor-data", json=payload)
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["shipment_id"] == 1023
    assert data["temperature_c"] == 5.2


def test_post_sensor_data_missing_fields(client):
    resp = client.post("/api/sensor-data", json={"shipment_id": 1023})
    assert resp.status_code == 400


def test_get_sensor_data(client):
    client.post("/api/sensor-data", json={
        "shipment_id": 1023, "sensor_id": "S1",
        "timestamp": "2026-08-04T10:00:00Z", "temperature_c": 4.0,
    })
    resp = client.get("/api/sensor-data/1023")
    assert resp.status_code == 200
    assert len(resp.get_json()) == 1
