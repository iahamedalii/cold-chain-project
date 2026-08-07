import { MapContainer, TileLayer, Marker, Polyline, Popup } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "./RouteMap.css";
import { useRoadRoute } from "../hooks/useRoadRoute";

import markerIcon2x from "leaflet/dist/images/marker-icon-2x.png";
import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
});

function dotIcon(color) {
  return L.divIcon({
    className: "",
    html: `<div style="width:14px;height:14px;border-radius:50%;background:${color};border:2px solid white;box-shadow:0 0 3px rgba(0,0,0,0.4);"></div>`,
    iconSize: [14, 14],
    iconAnchor: [7, 7],
  });
}
const recommendedIcon = dotIcon("#dc2626");
const originalIcon = dotIcon("#94a3b8");
const facilityIcon = dotIcon("#16a34a");

export default function RouteMap({ shipment, route, nodeCoords, nearbyFacilities, plannedPath }) {
  if (!shipment || !shipment.location?.lat || !nodeCoords) return null;

  const currentPos = [shipment.location.lat, shipment.location.lng];
  const hasRoute = !!route;
  const isRerouted = hasRoute && route.original_destination !== route.recommended_destination;

  const lookupCoords = (name) => {
    const c = nodeCoords[name];
    return c ? [c.lat, c.lng] : null;
  };

  const recommendedDestCoords = hasRoute ? lookupCoords(route.recommended_destination) : null;
  const originalDestCoords = lookupCoords(shipment.destination_location);

  const plannedPathCoords = plannedPath
    ? plannedPath.path.map((node) => lookupCoords(node)).filter(Boolean)
    : [];
  const reroutePathCoords = hasRoute
    ? route.path.map((node) => lookupCoords(node)).filter(Boolean)
    : [];

  // Waypoint sequences (graph-node straight-line points) used as input
  // to the real road router -- these decide WHERE the road route goes,
  // not how it's drawn.
  const originalWaypoints = plannedPathCoords.length > 0
    ? [currentPos, ...plannedPathCoords]
    : (originalDestCoords ? [currentPos, originalDestCoords] : null);
  const recommendedWaypoints = hasRoute
    ? [currentPos, ...reroutePathCoords, ...(recommendedDestCoords ? [recommendedDestCoords] : [])]
    : null;

  const { path: originalRoadPath, loading: originalRoadLoading } = useRoadRoute(originalWaypoints);
  const { path: recommendedRoadPath, loading: recommendedRoadLoading } = useRoadRoute(recommendedWaypoints);

  // Fall back to the straight-line waypoints if the road router hasn't
  // returned yet (or failed) -- something always renders.
  const originalRoute = originalRoadPath ?? originalWaypoints ?? [];
  const recommendedRoute = recommendedRoadPath ?? recommendedWaypoints ?? [];

  const boundsPoints = [
    currentPos,
    ...(recommendedDestCoords ? [recommendedDestCoords] : []),
    ...(originalDestCoords ? [originalDestCoords] : []),
    ...(nearbyFacilities?.map((f) => [f.lat, f.lng]) ?? []),
  ];

  return (
    <div>
      <MapContainer
        bounds={boundsPoints}
        boundsOptions={{ padding: [40, 40] }}
        style={{ height: "420px", width: "100%", borderRadius: "0.5rem" }}
      >
        <TileLayer
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution='&copy; OpenStreetMap contributors'
        />

        <Marker position={currentPos}>
          <Popup>Shipment #{shipment.shipment_id} — current position ({shipment.location.name})</Popup>
        </Marker>

        {originalDestCoords && (
          <Marker position={originalDestCoords} icon={originalIcon}>
            <Popup>{isRerouted ? "Original destination" : "Destination"}: {shipment.destination_location}</Popup>
          </Marker>
        )}

        {hasRoute && recommendedDestCoords && (
          <Marker position={recommendedDestCoords} icon={recommendedIcon}>
            <Popup>Recommended destination: {route.recommended_destination}</Popup>
          </Marker>
        )}

        {originalRoute.length > 0 && (
          <Polyline
            positions={originalRoute}
            pathOptions={{
              color: isRerouted ? "#94a3b8" : "#2563eb",
              dashArray: isRerouted ? "6 8" : undefined,
              weight: isRerouted ? 3 : 4,
              opacity: originalRoadLoading ? 0.5 : 1,
            }}
          />
        )}
        {hasRoute && recommendedRoute.length > 0 && (
          <Polyline
            positions={recommendedRoute}
            pathOptions={{ color: "#dc2626", weight: 4, opacity: recommendedRoadLoading ? 0.5 : 1 }}
          />
        )}

        {nearbyFacilities?.map((f) => (
          <Marker key={f.name} position={[f.lat, f.lng]} icon={facilityIcon}>
            <Popup>{f.name} — {f.distance_km} km away</Popup>
          </Marker>
        ))}
      </MapContainer>

      <div className="map-legend">
        <span><span className="legend-swatch current" /> Current position</span>
        {hasRoute && <span><span className="legend-swatch recommended" /> Recommended route</span>}
        <span><span className="legend-swatch original" /> {isRerouted ? "Original route" : "Planned route"}</span>
        <span><span className="legend-swatch facility" /> Nearby cold storage</span>
      </div>
    </div>
  );
}
