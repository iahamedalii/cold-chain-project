import { USE_MOCK, BASE_URL } from "./config";
import { mockShipments, mockSensorData } from "./mockData";

// NOTE: /api/shipments is not in the original backend contract — flagged to
// Member 3 to add. Frontend assumes it returns an array shaped like mockShipments.
export async function getShipments() {
  if (USE_MOCK) return mockShipments;
  const res = await fetch(`${BASE_URL}/shipments`);
  if (!res.ok) throw new Error("Failed to fetch shipments");
  return res.json();
}

export async function getSensorData(shipmentId) {
  if (USE_MOCK) return mockSensorData[shipmentId] ?? [];
  const res = await fetch(`${BASE_URL}/sensor-data/${shipmentId}`);
  if (!res.ok) throw new Error("Failed to fetch sensor data");
  return res.json();
}