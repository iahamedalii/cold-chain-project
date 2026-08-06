import { useState, useEffect } from "react";

// Generic wrapper: calls fetchFn, tracks { data, loading, error }.
// deps controls when it re-runs — pass [shipmentId] so it refetches
// automatically if the selected shipment changes.
export function useApiData(fetchFn, deps = []) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false; // guards against setting state after unmount
    setLoading(true);
    setError(null);

    fetchFn()
      .then((result) => { if (!cancelled) setData(result); })
      .catch((err) => { if (!cancelled) setError(err.message || "Something went wrong"); })
      .finally(() => { if (!cancelled) setLoading(false); });

    return () => { cancelled = true; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

  return { data, loading, error };
}