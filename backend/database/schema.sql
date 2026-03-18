CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS complaints (
    ticket_id VARCHAR(20) PRIMARY KEY,
    citizen_name VARCHAR(120) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    location TEXT,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    category VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Pending',
    department VARCHAR(120) NOT NULL,
    urgency INTEGER NOT NULL DEFAULT 5,
    channel VARCHAR(20) NOT NULL,
    sentiment VARCHAR(40) DEFAULT 'Neutral',
    summary TEXT,
    village VARCHAR(120),
    language VARCHAR(20) DEFAULT 'English',
    image_path TEXT,
    duplicate_of VARCHAR(20),
    cluster_alert BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP NULL,
    CONSTRAINT fk_duplicate_of FOREIGN KEY (duplicate_of) REFERENCES complaints(ticket_id)
);

CREATE TABLE IF NOT EXISTS officers (
    officer_id SERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    department VARCHAR(120) NOT NULL,
    zone VARCHAR(80) NOT NULL,
    email VARCHAR(200) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'officer',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS complaint_history (
    history_id SERIAL PRIMARY KEY,
    ticket_id VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL,
    updated_by VARCHAR(120) NOT NULL,
    timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    CONSTRAINT fk_ticket_history FOREIGN KEY (ticket_id) REFERENCES complaints(ticket_id)
);

CREATE INDEX IF NOT EXISTS idx_complaints_status ON complaints(status);
CREATE INDEX IF NOT EXISTS idx_complaints_category ON complaints(category);
CREATE INDEX IF NOT EXISTS idx_complaints_created_at ON complaints(created_at);
CREATE INDEX IF NOT EXISTS idx_complaints_lat_lng ON complaints(latitude, longitude);
CREATE INDEX IF NOT EXISTS idx_complaints_channel ON complaints(channel);

CREATE INDEX IF NOT EXISTS idx_history_ticket_id ON complaint_history(ticket_id);
CREATE INDEX IF NOT EXISTS idx_history_timestamp ON complaint_history(timestamp);
