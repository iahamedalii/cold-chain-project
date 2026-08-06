import { USE_MOCK, BASE_URL } from "./config";
import { mockRoutes } from "./mockData";

export async function getRoute(shipmentId) {
  if (USE_MOCK) return mockRoutes[shipmentId] ?? null;
  const res = await fetch(`${BASE_URL}/routes/${shipmentId}`);
  if (!res.ok) throw new Error("Failed to fetch route");
  return res.json();
}