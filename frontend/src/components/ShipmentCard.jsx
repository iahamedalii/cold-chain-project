import "./ShipmentCard.css";

const STATUS_STYLES = {
  IN_TRANSIT: { label: "In Transit", className: "status-transit" },
  AT_RISK: { label: "At Risk", className: "status-risk" },
  DELIVERED: { label: "Delivered", className: "status-delivered" },
};

function formatTimestamp(isoString) {
  return new Date(isoString).toLocaleString();
}

export default function ShipmentCard({ shipment }) {
  const status = STATUS_STYLES[shipment.status] ?? { label: shipment.status, className: "" };

  return (
    <div className="shipment-card">
      <div className="shipment-card-header">
        <span className="shipment-id">#{shipment.shipment_id}</span>
        <span className={`status-badge ${status.className}`}>{status.label}</span>
      </div>
      <div className="shipment-card-body">
        <div className="metric"><span className="metric-label">Temp</span><span>{shipment.current_temperature}Â°C</span></div>
        <div className="metric"><span className="metric-label">Humidity</span><span>{shipment.current_humidity}%</span></div>
        <div className="metric"><span className="metric-label">Location: </span><span>{shipment.location?.name}</span></div>
      </div>
      <div className="shipment-card-footer">Last updated: {formatTimestamp(shipment.last_update)}</div>
    </div>
  );
}
