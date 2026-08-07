import "./AlertHistoryTable.css";

const RISK_STYLES = {
  HIGH: "risk-high",
  MEDIUM: "risk-medium",
  LOW: "risk-low",
};

function formatTimestamp(iso) {
  return new Date(iso).toLocaleString();
}

export default function AlertHistoryTable({ alerts }) {
  const sorted = [...alerts].sort(
    (a, b) => new Date(b.timestamp ?? b.decision_timestamp) - new Date(a.timestamp ?? a.decision_timestamp)
  );

  return (
    <table className="alert-history-table">
      <thead>
        <tr>
          <th>Shipment</th>
          <th>Risk</th>
          <th>Action</th>
          <th>Time</th>
        </tr>
      </thead>
      <tbody>
        {sorted.map((a) => (
          <tr key={a.alert_id}>
            <td>#{a.shipment_id}</td>
            <td><span className={`risk-badge ${RISK_STYLES[a.risk_level] ?? ""}`}>{a.risk_level}</span></td>
            <td>{a.action_taken ?? a.action}</td>
            <td>{formatTimestamp(a.timestamp ?? a.decision_timestamp)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
