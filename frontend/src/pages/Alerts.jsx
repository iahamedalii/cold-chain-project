import { useAlerts } from "../hooks/useAlerts";
import { useShipments } from "../hooks/useShipments";
import AlertCard from "../components/AlertCard";
import AlertHistoryTable from "../components/AlertHistoryTable";
import "./Alerts.css";

export default function Alerts() {
  const { data: alerts, loading: alertsLoading, error: alertsError } = useAlerts();
  const { data: shipments } = useShipments();

  const findShipment = (id) => shipments?.find((s) => s.shipment_id === id);

  if (alertsLoading) return <p>Loading alerts...</p>;
  if (alertsError) return <p className="error-text">Error: {alertsError}</p>;
  if (!alerts || alerts.length === 0) return <p>No alerts.</p>;

  const highRisk = alerts.filter((a) => a.risk_level === "HIGH");

  return (
    <div>
      <h2>Alerts</h2>

      <section className="alerts-section">
        <h3>Needs Attention</h3>
        {highRisk.length === 0 ? (
          <p className="chart-note">No high-risk shipments right now.</p>
        ) : (
          <div className="alert-grid">
            {highRisk.map((a) => (
              <AlertCard key={a.alert_id} alert={a} shipment={findShipment(a.shipment_id)} />
            ))}
          </div>
        )}
      </section>

      <section className="alerts-section">
        <h3>Decision History</h3>
        <AlertHistoryTable alerts={alerts} />
      </section>
    </div>
  );
}