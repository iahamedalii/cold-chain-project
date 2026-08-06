export const mockShipments = [
  {
    shipment_id: 1023, status: "IN_TRANSIT",
    current_temperature: 4.2, current_humidity: 71,
    location: { lat: 12.9716, lng: 77.5946, name: "Near Node_4" },
    last_update: "2026-08-06T09:45:00Z"
  },
  {
    shipment_id: 1024, status: "AT_RISK",
    current_temperature: 8.7, current_humidity: 82,
    location: { lat: 13.0827, lng: 80.2707, name: "Near Node_2" },
    last_update: "2026-08-06T09:50:00Z"
  },
  {
    shipment_id: 1025, status: "DELIVERED",
    current_temperature: 3.9, current_humidity: 65,
    location: { lat: 19.0760, lng: 72.8777, name: "Warehouse_A" },
    last_update: "2026-08-06T08:30:00Z"
  }
];

export const mockSensorData = {
  1023: [
    { timestamp: "2026-08-06T06:00:00Z", temperature: 3.8, humidity: 68 },
    { timestamp: "2026-08-06T07:00:00Z", temperature: 4.0, humidity: 69 },
    { timestamp: "2026-08-06T08:00:00Z", temperature: 4.1, humidity: 70 },
    { timestamp: "2026-08-06T09:00:00Z", temperature: 4.2, humidity: 71 }
  ],
  1024: [
    { timestamp: "2026-08-06T06:00:00Z", temperature: 5.5, humidity: 74 },
    { timestamp: "2026-08-06T07:00:00Z", temperature: 6.8, humidity: 78 },
    { timestamp: "2026-08-06T08:00:00Z", temperature: 7.9, humidity: 80 },
    { timestamp: "2026-08-06T09:00:00Z", temperature: 8.7, humidity: 82 }
  ],
  1025: [
    { timestamp: "2026-08-06T05:00:00Z", temperature: 3.6, humidity: 63 },
    { timestamp: "2026-08-06T06:30:00Z", temperature: 3.8, humidity: 64 },
    { timestamp: "2026-08-06T08:00:00Z", temperature: 3.9, humidity: 65 }
  ]
};

export const mockPredictions = {
  1023: { shipment_id: 1023, spoilage_risk: 0.18, uncertainty: 0.04, model_version: "lstm_mc_dropout_v1", prediction_timestamp: "2026-08-06T09:45:05Z" },
  1024: { shipment_id: 1024, spoilage_risk: 0.85, uncertainty: 0.03, model_version: "lstm_mc_dropout_v1", prediction_timestamp: "2026-08-06T09:50:05Z" },
  1025: { shipment_id: 1025, spoilage_risk: 0.05, uncertainty: 0.02, model_version: "lstm_mc_dropout_v1", prediction_timestamp: "2026-08-06T08:30:05Z" }
};

export const mockDecisions = {
  1023: { shipment_id: 1023, risk_level: "LOW", uncertainty_level: "LOW", action: "MONITOR", alert_id: null, decision_timestamp: "2026-08-06T09:45:10Z" },
  1024: { shipment_id: 1024, risk_level: "HIGH", uncertainty_level: "LOW", action: "REROUTE", alert_id: 55, decision_timestamp: "2026-08-06T09:50:10Z" },
  1025: { shipment_id: 1025, risk_level: "LOW", uncertainty_level: "LOW", action: "NONE", alert_id: null, decision_timestamp: "2026-08-06T08:30:10Z" }
};

export const mockAlerts = [
  { shipment_id: 1024, risk_level: "HIGH", uncertainty_level: "LOW", action: "REROUTE", alert_id: 55, decision_timestamp: "2026-08-06T09:50:10Z" }
];

export const mockRoutes = {
  1023: { shipment_id: 1023, route_id: 11, original_destination: "Warehouse_A", recommended_destination: "Warehouse_A", path: ["Node_1", "Node_4"], distance_km: 18.2, estimated_arrival_minutes: 25, risk_reduction_pct: 0 },
  1024: { shipment_id: 1024, route_id: 12, original_destination: "Warehouse_A", recommended_destination: "ColdStorage_B", path: ["Node_1", "Node_4", "Node_9"], distance_km: 42.5, estimated_arrival_minutes: 55, risk_reduction_pct: 30 },
  1025: { shipment_id: 1025, route_id: 10, original_destination: "Warehouse_A", recommended_destination: "Warehouse_A", path: ["Node_1"], distance_km: 0, estimated_arrival_minutes: 0, risk_reduction_pct: 0 }
};

// Lat/lng per node so RouteMap (Leaflet) has coordinates to plot the path polyline.
export const mockNodeCoordinates = {
  Node_1: { lat: 12.9716, lng: 77.5946 },
  Node_4: { lat: 13.0827, lng: 80.2707 },
  Node_9: { lat: 17.3850, lng: 78.4867 }
};

export const mockPredictionHistory = {
  1023: [
    { timestamp: "2026-08-06T06:00:00Z", spoilage_risk: 0.10, uncertainty: 0.05 },
    { timestamp: "2026-08-06T07:00:00Z", spoilage_risk: 0.13, uncertainty: 0.05 },
    { timestamp: "2026-08-06T08:00:00Z", spoilage_risk: 0.15, uncertainty: 0.04 },
    { timestamp: "2026-08-06T09:00:00Z", spoilage_risk: 0.18, uncertainty: 0.04 }
  ],
  1024: [
    { timestamp: "2026-08-06T06:00:00Z", spoilage_risk: 0.30, uncertainty: 0.08 },
    { timestamp: "2026-08-06T07:00:00Z", spoilage_risk: 0.52, uncertainty: 0.06 },
    { timestamp: "2026-08-06T08:00:00Z", spoilage_risk: 0.71, uncertainty: 0.04 },
    { timestamp: "2026-08-06T09:00:00Z", spoilage_risk: 0.85, uncertainty: 0.03 }
  ],
  1025: [
    { timestamp: "2026-08-06T05:00:00Z", spoilage_risk: 0.04, uncertainty: 0.02 },
    { timestamp: "2026-08-06T06:30:00Z", spoilage_risk: 0.05, uncertainty: 0.02 },
    { timestamp: "2026-08-06T08:00:00Z", spoilage_risk: 0.05, uncertainty: 0.02 }
  ]
};