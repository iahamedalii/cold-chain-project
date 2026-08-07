import { BASE_URL } from "./config";

export async function getGraphNodes() {
  const res = await fetch(`${BASE_URL}/graph/nodes`);
  if (!res.ok) throw new Error("Failed to fetch graph nodes");
  return res.json();
}
