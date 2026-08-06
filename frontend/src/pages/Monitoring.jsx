import { useShipments } from "../hooks/useShipments";
import ShipmentCard from "../components/ShipmentCard";
import "./Monitoring.css";

export default function Monitoring() {
  const { data: shipments, loading, error } = useShipments();

  if (loading) return <p>Loading shipments...</p>;
  if (error) return <p className="error-text">Error: {error}</p>;
  if (!shipments || shipments.length === 0) return <p>No active shipments.</p>;

  return (
    <div>
      <h2>Active Shipments</h2>
      <div className="shipment-grid">
        {shipments.map((s) => (
          <ShipmentCard key={s.shipment_id} shipment={s} />
        ))}
      </div>
    </div>
  );
}