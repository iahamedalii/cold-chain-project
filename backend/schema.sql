-- Locked schema (Phase 3). Foundation implements this via Alembic
-- migrations in the shared repo; this file is only for standing up your
-- own local Postgres DB before those migrations are merged. Same schema
-- either way, so nothing here gets redone later.

CREATE TABLE shipments (
    shipment_id SERIAL PRIMARY KEY,
    cargo_type VARCHAR(50) NOT NULL,
    source_location VARCHAR(100),
    destination_location VARCHAR(100),
    status VARCHAR(20) DEFAULT 'in_transit',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE sensor_readings (
    reading_id SERIAL PRIMARY KEY,
    shipment_id INTEGER REFERENCES shipments(shipment_id),
    sensor_id VARCHAR(20),
    timestamp TIMESTAMP NOT NULL,
    temperature_c FLOAT,
    humidity_pct FLOAT,
    light_lux FLOAT,
    co2_ppm FLOAT,
    latitude FLOAT,
    longitude FLOAT
);

CREATE TABLE predictions (
    prediction_id SERIAL PRIMARY KEY,
    shipment_id INTEGER REFERENCES shipments(shipment_id),
    spoilage_risk FLOAT,
    uncertainty FLOAT,
    model_version VARCHAR(50),
    prediction_timestamp TIMESTAMP DEFAULT NOW()
);

CREATE TABLE warehouses (
    warehouse_id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    latitude FLOAT,
    longitude FLOAT,
    storage_capacity INTEGER,
    is_available BOOLEAN DEFAULT TRUE
);

CREATE TABLE routes (
    route_id SERIAL PRIMARY KEY,
    shipment_id INTEGER REFERENCES shipments(shipment_id),
    original_destination VARCHAR(100),
    recommended_destination VARCHAR(100),
    path TEXT,
    distance_km FLOAT,
    estimated_arrival_minutes INTEGER,
    risk_reduction_pct FLOAT,
    status VARCHAR(20) DEFAULT 'proposed',
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE alerts (
    alert_id SERIAL PRIMARY KEY,
    shipment_id INTEGER REFERENCES shipments(shipment_id),
    alert_type VARCHAR(20),
    risk_level VARCHAR(10),
    uncertainty_level VARCHAR(10),
    action_taken VARCHAR(20),
    timestamp TIMESTAMP DEFAULT NOW()
);