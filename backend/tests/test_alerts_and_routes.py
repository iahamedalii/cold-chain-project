def test_alerts_list_empty_then_populated(client):
    resp = client.get("/api/alerts")
    assert resp.status_code == 200
    assert resp.get_json() == []

    client.post("/api/sensor-data", json={
        "shipment_id": 1023, "sensor_id": "S1",
        "timestamp": "2026-08-04T10:00:00Z", "temperature_c": 15.0,
    })
    client.post("/api/predict", json={"shipment_id": 1023})

    resp = client.get("/api/alerts")
    assert resp.status_code == 200
    assert len(resp.get_json()) >= 1


def test_route_404_when_no_reroute_triggered(client):
    resp = client.get("/api/routes/1023")
    assert resp.status_code == 404
