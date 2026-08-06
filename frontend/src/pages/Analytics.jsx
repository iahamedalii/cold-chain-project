import { useState, useEffect } from "react";
import { useShipments } from "../hooks/useShipments";
import { useSensorData } from "../hooks/useSensorData";
import { usePredictionHistory } from "../hooks/usePredictionHistory";
import TrendChart from "../components/TrendChart";
import RiskUncertaintyChart from "../components/RiskUncertaintyChart";
import "./Analytics.css";

export default function Analytics() {
  const { data: shipments, loading: shipmentsLoading, error: shipmentsError } = useShipments();
  const [selectedId, setSelectedId] = useState(null);

  // Default to the first shipment once the list loads.
  useEffect(() => {
    if (shipments && shipments.length > 0 && selectedId === null) {
      setSelectedId(shipments[0].shipment_id);
    }
  }, [shipments, selectedId]);

  const { data: sensorData, loading: sensorLoading, error: sensorError } = useSensorData(selectedId);
  const { data: predictionHistory, loading: predLoading, error: predError } = usePredictionHistory(selectedId);

  if (shipmentsLoading) return <p>Loading shipments...</p>;
  if (shipmentsError) return <p className="error-text">Error: {shipmentsError}</p>;
  if (!shipments || shipments.length === 0) return <p>No shipments available.</p>;

  return (
    <div>
      <div className="analytics-header">
        <h2>Analytics</h2>
        <select value={selectedId ?? ""} onChange={(e) => setSelectedId(Number(e.target.value))}>
          {shipments.map((s) => (
            <option key={s.shipment_id} value={s.shipment_id}>Shipment #{s.shipment_id}</option>
          ))}
        </select>
      </div>

      <section className="analytics-section">
        <h3>Temperature & Humidity Trend</h3>
        {sensorLoading && <p>Loading sensor data...</p>}
        {sensorError && <p className="error-text">Error: {sensorError}</p>}
        {sensorData && sensorData.length === 0 && <p>No sensor data for this shipment.</p>}
        {sensorData && sensorData.length > 0 && <TrendChart data={sensorData} />}
      </section>

      <section className="analytics-section">
        <h3>Spoilage Risk & Prediction Uncertainty</h3>
        {predLoading && <p>Loading predictions...</p>}
        {predError && <p className="error-text">Error: {predError}</p>}
        {predictionHistory && predictionHistory.length === 0 && <p>No predictions for this shipment.</p>}
        {predictionHistory && predictionHistory.length > 0 && <RiskUncertaintyChart data={predictionHistory} />}
        <p className="chart-note">Shaded band = model uncertainty range around the predicted risk.</p>
      </section>
    </div>
  );
}