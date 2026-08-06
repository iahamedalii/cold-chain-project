def test_predict_pipeline_creates_prediction_and_alert(client):
    client.post("/api/sensor-data", json={
        "shipment_id": 1023, "sensor_id": "S1",
        "timestamp": "2026-08-04T10:00:00Z", "temperature_c": 15.0,
    })
    resp = client.post("/api/predict", json={"shipment_id": 1023})
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["shipment_id"] == 1023
    assert 0.0 <= data["spoilage_risk"] <= 1.0

    decision_resp = client.get("/api/decisions/1023")
    assert decision_resp.status_code == 200


def test_predict_unknown_shipment_404(client):
    resp = client.post("/api/predict", json={"shipment_id": 9999})
    assert resp.status_code == 404
