-- ==========================================
-- Water Intake Tracking
-- Adds water_intake_logs table for hydration monitoring
-- ==========================================

CREATE TABLE IF NOT EXISTS water_intake_logs (
    id SERIAL,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Intake measurement
    amount_ml INTEGER NOT NULL CHECK (amount_ml >= 0 AND amount_ml <= 5000),

    -- Source tracking (mirrors physical_activity_metrics pattern)
    data_source VARCHAR(50), -- e.g., 'Manual', 'Fitbit', 'Apple Watch', 'Google Fit'

    PRIMARY KEY (id, recorded_at)
);

-- Convert to TimescaleDB hypertable (consistent with physical_activity_metrics)
SELECT create_hypertable('water_intake_logs', 'recorded_at', if_not_exists => TRUE);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_water_intake_user_time
    ON water_intake_logs (user_id, recorded_at DESC);
