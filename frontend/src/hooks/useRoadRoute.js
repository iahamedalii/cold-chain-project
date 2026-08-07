import { useState, useEffect } from "react";
import { fetchRoadRoute } from "../utils/osrm";

// waypoints: array of [lat, lng] in visiting order, or null/undefined to skip.
export function useRoadRoute(waypoints) {
  const [path, setPath] = useState(null);
  const [loading, setLoading] = useState(false);
  const key = waypoints && waypoints.length >= 2 ? JSON.stringify(waypoints) : null;

  useEffect(() => {
    if (!key) {
      setPath(null);
      return;
    }
    let cancelled = false;
    setLoading(true);
    fetchRoadRoute(JSON.parse(key))
      .then((result) => { if (!cancelled) setPath(result); })
      .catch(() => { if (!cancelled) setPath(null); })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);

  return { path, loading };
}
