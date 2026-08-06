import { MapContainer, TileLayer, Marker, Polyline, Popup } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "./RouteMap.css";
import { mockNodeCoordinates, mockFacilityCoordinates } from "../services/mockData";

import markerIcon2x from "leaflet/dist/images/marker-icon-2x.png";
import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
});

// Small colored dot markers for destinations/facilities — deliberately simpler
// than the default pin, so the current-position pin stays the visual anchor
// and the map doesn't get cluttered with several identical pins.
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

export default function RouteMap({ shipment, route, nearbyFacilities }) {
  if (!shipment || !route) return null;

  const currentPos = [shipment.location.lat, shipment.location.lng];
  const originalDestCoords = mockFacilityCoordinates[route.original_destination];
  const recommendedDestCoords = mockFacilityCoordinates[route.recommended_destination];
  const isRerouted = route.original_destination !== route.recommended_destination;

  const pathCoords = route.path
    .map((node) => mockNodeCoordinates[node])
    .filter(Boolean)
    .map((c) => [c.lat, c.lng]);

  const recommendedRoute = [
    currentPos,
    ...pathCoords,
    ...(recommendedDestCoords ? [[recommendedDestCoords.lat, recommendedDestCoords.lng]] : []),
  ];
  const originalRoute = originalDestCoords ? [currentPos, [originalDestCoords.lat, originalDestCoords.lng]] : [];

  // Auto-fit the map to every point that matters, instead of guessing a zoom level —
  // this is what stops long real-world routes from running off the visible frame.
  const boundsPoints = [
    currentPos,
    ...(recommendedDestCoords ? [[recommendedDestCoords.lat, recommendedDestCoords.lng]] : []),
    ...(originalDestCoords ? [[originalDestCoords.lat, originalDestCoords.lng]] : []),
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
          <Popup>Shipment #{shipment.shipment_id} — current position</Popup>
        </Marker>

        {isRerouted && originalDestCoords && (
          <Marker position={[originalDestCoords.lat, originalDestCoords.lng]} icon={originalIcon}>
            <Popup>Original destination: {route.original_destination}</Popup>
          </Marker>
        )}

        {recommendedDestCoords && (
          <Marker position={[recommendedDestCoords.lat, recommendedDestCoords.lng]} icon={recommendedIcon}>
            <Popup>Recommended destination: {route.recommended_destination}</Popup>
          </Marker>
        )}

        {isRerouted && originalRoute.length > 0 && (
          <Polyline positions={originalRoute} pathOptions={{ color: "#94a3b8", dashArray: "6 8", weight: 3 }} />
        )}
        <Polyline positions={recommendedRoute} pathOptions={{ color: "#dc2626", weight: 4 }} />

        {nearbyFacilities?.map((f) => (
          <Marker key={f.name} position={[f.lat, f.lng]} icon={facilityIcon}>
            <Popup>{f.name} — {f.distance_km} km away</Popup>
          </Marker>
        ))}
      </MapContainer>

      <div className="map-legend">
        <span><span className="legend-swatch current" /> Current position</span>
        <span><span className="legend-swatch recommended" /> Recommended route</span>
        {isRerouted && <span><span className="legend-swatch original" /> Original route</span>}
        <span><span className="legend-swatch facility" /> Nearby cold storage</span>
      </div>
    </div>
  );
}