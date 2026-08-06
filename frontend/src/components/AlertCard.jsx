import "./AlertCard.css";

function formatTimestamp(iso) {
  return new Date(iso).toLocaleString();
}

export default function AlertCard({ alert, shipment }) {
  return (
    <div className="alert-card">
      <div className="alert-card-header">
        <span className="alert-shipment-id">Shipment #{alert.shipment_id}</span>
        <span className="alert-action-badge">{alert.action}</span>
      </div>
      {shipment && (
        <div className="alert-context">
          {shipment.current_temperature}°C · {shipment.location?.name}
        </div>
      )}
      <div className="alert-timestamp">{formatTimestamp(alert.decision_timestamp)}</div>
    </div>
  );
}