import { USE_MOCK, BASE_URL } from "./config";
import { mockAlerts, mockDecisions } from "./mockData";

export async function getAlerts() {
  if (USE_MOCK) return mockAlerts;
  const res = await fetch(`${BASE_URL}/alerts`);
  if (!res.ok) throw new Error("Failed to fetch alerts");
  return res.json();
}

export async function getDecision(shipmentId) {
  if (USE_MOCK) return mockDecisions[shipmentId] ?? null;
  const res = await fetch(`${BASE_URL}/decisions/${shipmentId}`);
  if (!res.ok) throw new Error("Failed to fetch decision");
  return res.json();
}