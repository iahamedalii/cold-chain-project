// Uses OSRM's free public demo routing server to snap our graph
// waypoints onto real road geometry. Rate-limited, best-effort --
// fine for a demo/project, not a production dependency.
export async function fetchRoadRoute(waypoints) {
  if (!waypoints || waypoints.length < 2) return null;
  const coordStr = waypoints.map(([lat, lng]) => `${lng},${lat}`).join(";");
  const url = `https://router.project-osrm.org/route/v1/driving/${coordStr}?overview=full&geometries=geojson`;
  const res = await fetch(url);
  if (!res.ok) throw new Error("Failed to fetch road route");
  const data = await res.json();
  if (!data.routes || data.routes.length === 0) return null;
  return data.routes[0].geometry.coordinates.map(([lng, lat]) => [lat, lng]);
}
