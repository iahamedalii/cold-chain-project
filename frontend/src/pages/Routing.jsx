import { useState, useEffect } from "react";
import { useShipments } from "../hooks/useShipments";
import { useRoute } from "../hooks/useRoute";
import { useNearbyFacilities } from "../hooks/useNearbyFacilities";
import { useGraphNodes } from "../hooks/useGraphNodes";
import { usePlannedPath } from "../hooks/usePlannedPath";
import RouteMap from "../components/RouteMap";
import "./Routing.css";

export default function Routing() {
  const { data: shipments, loading: shipmentsLoading, error: shipmentsError } = useShipments();
  const [selectedId, setSelectedId] = useState(null);

  useEffect(() => {
    if (shipments && shipments.length > 0 && selectedId === null) {
      setSelectedId(shipments[0].shipment_id);
    }
  }, [shipments, selectedId]);

  const selectedShipment = shipments?.find((s) => s.shipment_id === selectedId);
  const { data: route, loading: routeLoading, error: routeError } = useRoute(selectedId);
  const { data: nearbyFacilities, loading: facilitiesLoading } = useNearbyFacilities(selectedId);
  const { data: nodeCoords, loading: nodesLoading } = useGraphNodes();
  const { data: plannedPath } = usePlannedPath(selectedId);

  if (shipmentsLoading || nodesLoading) return <p>Loading shipments...</p>;
  if (shipmentsError) return <p className="error-text">Error: {shipmentsError}</p>;
  if (!shipments || shipments.length === 0) return <p>No shipments available.</p>;

  return (
    <div>
      <div className="routing-header">
        <h2>Routing</h2>
        <select value={selectedId ?? ""} onChange={(e) => setSelectedId(Number(e.target.value))}>
          {shipments.map((s) => (
            <option key={s.shipment_id} value={s.shipment_id}>Shipment #{s.shipment_id}</option>
          ))}
        </select>
      </div>

      {routeLoading && <p>Loading route...</p>}
      {routeError && <p className="error-text">Error: {routeError}</p>}
      {!routeLoading && !routeError && !route && <p className="chart-note">No reroute recommended for this shipment — showing current position.</p>}

      {selectedShipment && nodeCoords && (
        <>
          <RouteMap shipment={selectedShipment} route={route} nodeCoords={nodeCoords} nearbyFacilities={nearbyFacilities} plannedPath={plannedPath} />

          {route && (
            <div className="route-info">
              <div><span className="route-label">Original destination</span>{route.original_destination}</div>
              <div><span className="route-label">Recommended destination</span>{route.recommended_destination}</div>
              <div><span className="route-label">Distance</span>{route.distance_km} km</div>
              <div><span className="route-label">ETA</span>{route.estimated_arrival_minutes} min</div>
              <div><span className="route-label">Risk reduction</span>{route.risk_reduction_pct}%</div>
            </div>
          )}

          {!facilitiesLoading && (!nearbyFacilities || nearbyFacilities.length === 0) && (
            <p className="chart-note">No nearby cold-storage facilities found for this shipment.</p>
          )}
        </>
      )}
    </div>
  );
}
