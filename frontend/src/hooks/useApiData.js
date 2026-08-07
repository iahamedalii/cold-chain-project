import { useState, useEffect } from "react";
// Generic wrapper: calls fetchFn, tracks { data, loading, error }.
// deps controls when it re-runs — pass [shipmentId] so it refetches
// automatically if the selected shipment changes.
// skip: when true, doesn't fetch at all — use this while shipmentId
// is still null/undefined on first render, before the shipment list loads.
export function useApiData(fetchFn, deps = [], skip = false) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(!skip);
  const [error, setError] = useState(null);
  useEffect(() => {
    if (skip) {
      setLoading(false);
      return;
    }
    let cancelled = false;
    setLoading(true);
    setError(null);
    fetchFn()
      .then((result) => { if (!cancelled) setData(result); })
      .catch((err) => { if (!cancelled) setError(err.message || "Something went wrong"); })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, skip]);
  return { data, loading, error };
}