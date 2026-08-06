import { USE_MOCK, BASE_URL } from "./config";
import { mockPredictions } from "./mockData";

export async function getPredictions(shipmentId) {
  if (USE_MOCK) return mockPredictions[shipmentId] ?? null;
  const res = await fetch(`${BASE_URL}/predictions/${shipmentId}`);
  if (!res.ok) throw new Error("Failed to fetch predictions");
  return res.json();
}
import { mockPredictionHistory } from "./mockData";

export async function getPredictionHistory(shipmentId) {
  if (USE_MOCK) return mockPredictionHistory[shipmentId] ?? [];
  const res = await fetch(`${BASE_URL}/predictions/${shipmentId}/history`);
  if (!res.ok) throw new Error("Failed to fetch prediction history");
  return res.json();
}  