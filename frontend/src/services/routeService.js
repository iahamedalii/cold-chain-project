import { USE_MOCK, BASE_URL } from "./config";
import { mockRoutes, mockNearbyFacilities } from "./mockData";

export async function getRoute(shipmentId) {
  if (USE_MOCK) return mockRoutes[shipmentId] ?? null;
  const res = await fetch(`${BASE_URL}/routes/${shipmentId}`);
  if (!res.ok) throw new Error("Failed to fetch route");
  return res.json();
}

export async function getNearbyFacilities(shipmentId) {
  if (USE_MOCK) return mockNearbyFacilities[shipmentId] ?? [];
  const res = await fetch(`${BASE_URL}/routes/${shipmentId}/nearby-facilities`);
  if (!res.ok) throw new Error("Failed to fetch nearby facilities");
  return res.json();
}