-- ==========================================
-- MVP Database Setup Schema
-- Columnar DB using TimescaleDB for time-series data
-- ==========================================

-- Enable TimescaleDB extension for columnar storage
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- ==========================================
-- 1. Core & Authentication
-- ==========================================

CREATE TABLE companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    industry VARCHAR(100),
    subscription_tier VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Legacy schema reconciliation (safe no-ops on clean DB)
DO $$
BEGIN
    IF to_regclass('public.analytics_company') IS NOT NULL
       AND to_regclass('public.companies') IS NULL THEN
        ALTER TABLE analytics_company RENAME TO companies;
    END IF;
END
$$;

ALTER TABLE IF EXISTS companies
ADD COLUMN IF NOT EXISTS subscription_tier VARCHAR(50);

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    company_id INTEGER REFERENCES companies(id) ON DELETE CASCADE,
    email VARCHAR(255) UNIQUE NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    date_joined TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    last_login TIMESTAMP,
    -- MVP-required fields
    age_range VARCHAR(20),
    employment_category VARCHAR(50),
    location VARCHAR(100),
    gender VARCHAR(20),
    data_consent_agreed BOOLEAN DEFAULT FALSE,
    data_consent_date TIMESTAMP
);

-- ==========================================
-- 2. Emotions Reference Table (Lookup Data)
-- ==========================================

CREATE TABLE emotions (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    category VARCHAR(20),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Seed initial emotions
INSERT INTO emotions (name, category) VALUES
    ('Happy', 'positive'),
    ('Excited', 'positive'),
    ('Calm', 'positive'),
    ('Grateful', 'positive'),
    ('Energetic', 'positive'),
    ('Hopeful', 'positive'),
    ('Confident', 'positive'),
    ('Anxious', 'negative'),
    ('Stressed', 'negative'),
    ('Sad', 'negative'),
    ('Angry', 'negative'),
    ('Frustrated', 'negative'),
    ('Overwhelmed', 'negative'),
    ('Tired', 'negative'),
    ('Lonely', 'negative'),
    ('Bored', 'neutral'),
    ('Neutral', 'neutral'),
    ('Uncertain', 'neutral')
ON CONFLICT (name) DO NOTHING;

CREATE INDEX IF NOT EXISTS idx_emotions_category ON emotions (category);
CREATE INDEX IF NOT EXISTS idx_emotions_active ON emotions (is_active);

-- Burnout risk levels reference table
CREATE TABLE burnout_risk_levels (
    id SERIAL PRIMARY KEY,
    name VARCHAR(20) NOT NULL UNIQUE,
    severity_order INTEGER NOT NULL UNIQUE,
    display_color VARCHAR(20),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Seed burnout risk levels
INSERT INTO burnout_risk_levels (id, name, severity_order, display_color) VALUES
    (1, 'low', 1, '#22c55e'),
    (2, 'medium', 2, '#f59e0b'),
    (3, 'high', 3, '#ef4444')
ON CONFLICT (id) DO NOTHING;

SELECT setval('burnout_risk_levels_id_seq', (SELECT MAX(id) FROM burnout_risk_levels));

CREATE INDEX IF NOT EXISTS idx_burnout_risk_severity ON burnout_risk_levels (severity_order);

-- ==========================================
-- 3. Baseline Check-in (MVP Core Feature)
-- ==========================================

CREATE TABLE baseline_checkins (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    checkin_timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    energy_level INTEGER CHECK (energy_level >= 1 AND energy_level <= 10),
    stress_level INTEGER CHECK (stress_level >= 1 AND stress_level <= 10),
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Convert to TimescaleDB hypertable
SELECT create_hypertable('baseline_checkins', 'checkin_timestamp', if_not_exists => TRUE);

CREATE INDEX IF NOT EXISTS idx_baseline_checkins_user_time ON baseline_checkins (user_id, checkin_timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_baseline_checkins_energy ON baseline_checkins (energy_level);
CREATE INDEX IF NOT EXISTS idx_baseline_checkins_stress ON baseline_checkins (stress_level);

-- Junction table for baseline check-in emotions
CREATE TABLE baseline_checkin_emotions (
    id SERIAL PRIMARY KEY,
    checkin_id INTEGER REFERENCES baseline_checkins(id) ON DELETE CASCADE,
    emotion_id INTEGER REFERENCES emotions(id) ON DELETE CASCADE,
    position INTEGER CHECK (position >= 1 AND position <= 3),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (checkin_id, emotion_id),
    UNIQUE (checkin_id, position)
);

CREATE INDEX IF NOT EXISTS idx_checkin_emotions_checkin ON baseline_checkin_emotions (checkin_id);
CREATE INDEX IF NOT EXISTS idx_checkin_emotions_emotion ON baseline_checkin_emotions (emotion_id);
CREATE INDEX IF NOT EXISTS idx_checkin_emotions_position ON baseline_checkin_emotions (checkin_id, position);

-- ==========================================
-- 4. Raw Behavioral Data (Columnar Storage)
-- ==========================================

CREATE TABLE physical_activity_metrics (
    id SERIAL,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    steps_count INTEGER DEFAULT 0,
    calories_burned INTEGER DEFAULT 0,
    heart_rate_bpm INTEGER,
    active_minutes INTEGER DEFAULT 0,
    distance_meters DECIMAL(10, 2),
    sleep_minutes INTEGER,
    data_source VARCHAR(50),
    PRIMARY KEY (id, recorded_at)
);

SELECT create_hypertable('physical_activity_metrics', 'recorded_at', if_not_exists => TRUE);
CREATE INDEX IF NOT EXISTS idx_physical_metrics_user_time ON physical_activity_metrics (user_id, recorded_at DESC);

-- ==========================================
-- 5. Wellness Sentiment Tracking (MVP Focus)
-- ==========================================

CREATE TABLE sentiment_logs (
    id SERIAL,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    logged_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    sentiment_category VARCHAR(30),
    sentiment_score DECIMAL(3, 2) CHECK (sentiment_score >= -1.0 AND sentiment_score <= 1.0),
    trigger_source VARCHAR(50),
    trigger_id INTEGER,
    content_snippet TEXT,
    PRIMARY KEY (id, logged_at)
);

SELECT create_hypertable('sentiment_logs', 'logged_at', if_not_exists => TRUE);
CREATE INDEX IF NOT EXISTS idx_sentiment_logs_user_time ON sentiment_logs (user_id, logged_at DESC);
CREATE INDEX IF NOT EXISTS idx_sentiment_logs_category ON sentiment_logs (sentiment_category);

-- Junction table for sentiment log emotions
CREATE TABLE sentiment_log_emotions (
    id SERIAL PRIMARY KEY,
    sentiment_log_id INTEGER REFERENCES sentiment_logs(id) ON DELETE CASCADE,
    emotion_id INTEGER REFERENCES emotions(id) ON DELETE CASCADE,
    confidence_score DECIMAL(3, 2) CHECK (confidence_score >= 0.0 AND confidence_score <= 1.0),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (sentiment_log_id, emotion_id)
);

CREATE INDEX IF NOT EXISTS idx_sentiment_emotions_log ON sentiment_log_emotions (sentiment_log_id);
CREATE INDEX IF NOT EXISTS idx_sentiment_emotions_emotion ON sentiment_log_emotions (emotion_id);
CREATE INDEX IF NOT EXISTS idx_sentiment_emotions_confidence ON sentiment_log_emotions (confidence_score DESC);

-- ==========================================
-- 6. Burnout Risk Tracking (Time-Series Feature)
-- ==========================================

CREATE TABLE burnout_assessments (
    id SERIAL,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    assessed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    risk_level_id INTEGER NOT NULL REFERENCES burnout_risk_levels(id) ON DELETE RESTRICT,
    assessment_source VARCHAR(30) CHECK (assessment_source IN ('self_reported', 'ai_generated', 'manager_assigned')) NOT NULL,
    confidence_score DECIMAL(3, 2) CHECK (confidence_score IS NULL OR (confidence_score >= 0.0 AND confidence_score <= 1.0)),
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (id, assessed_at)
);

SELECT create_hypertable('burnout_assessments', 'assessed_at', if_not_exists => TRUE);
CREATE INDEX IF NOT EXISTS idx_burnout_user_time ON burnout_assessments (user_id, assessed_at DESC);
CREATE INDEX IF NOT EXISTS idx_burnout_risk_level ON burnout_assessments (risk_level_id);
CREATE INDEX IF NOT EXISTS idx_burnout_source ON burnout_assessments (assessment_source);

-- ==========================================
-- 7. Habits & Goals (Legacy Support)
-- ==========================================

CREATE TABLE habit_definitions (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(50),
    is_default BOOLEAN DEFAULT FALSE
);

CREATE TABLE user_habits (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    habit_definition_id INTEGER REFERENCES habit_definitions(id) ON DELETE CASCADE,
    assigned_date DATE DEFAULT CURRENT_DATE,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE habit_completions (
    id SERIAL PRIMARY KEY,
    user_habit_id INTEGER REFERENCES user_habits(id) ON DELETE CASCADE,
    completion_date DATE NOT NULL,
    status VARCHAR(50),
    UNIQUE(user_habit_id, completion_date)
);

-- ==========================================
-- 8. Learning & Events (Legacy Support)
-- ==========================================

CREATE TABLE courses (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    instructor VARCHAR(100),
    category VARCHAR(100),
    total_lessons INTEGER DEFAULT 0,
    duration_minutes INTEGER DEFAULT 0
);

CREATE TABLE user_course_enrollments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    course_id INTEGER REFERENCES courses(id) ON DELETE CASCADE,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    progress_percent INTEGER DEFAULT 0,
    status VARCHAR(50) DEFAULT 'In Progress'
);

CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    event_type VARCHAR(50),
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP
);

CREATE TABLE event_interactions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    event_id INTEGER REFERENCES events(id) ON DELETE CASCADE,
    viewed_at TIMESTAMP,
    rsvp_status VARCHAR(50),
    attended BOOLEAN DEFAULT FALSE
);

-- ==========================================
-- 9. Community & Support (Legacy Support)
-- ==========================================

CREATE TABLE content_topics (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE community_posts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    topic_id INTEGER REFERENCES content_topics(id) ON DELETE SET NULL,
    title VARCHAR(255),
    body TEXT,
    post_type VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE post_interactions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    post_id INTEGER REFERENCES community_posts(id) ON DELETE CASCADE,
    interaction_type VARCHAR(20),
    comment_body TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE appointments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    provider_name VARCHAR(100),
    appointment_type VARCHAR(50),
    scheduled_for TIMESTAMP NOT NULL,
    status VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE ai_chat_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP,
    detected_topic VARCHAR(100),
    message_count INTEGER DEFAULT 0
);

-- ==========================================
-- 10. Analytics Aggregates
-- ==========================================

CREATE TABLE daily_wellness_metrics (
    id SERIAL PRIMARY KEY,
    company_id INTEGER REFERENCES companies(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    engagement_score DOUBLE PRECISION,
    sentiment_score DOUBLE PRECISION,
    response_count INTEGER DEFAULT 0,
    UNIQUE(company_id, date)
);

ALTER TABLE IF EXISTS daily_wellness_metrics
DROP COLUMN IF EXISTS created_at;

-- Materialized view for daily company aggregates
CREATE MATERIALIZED VIEW IF NOT EXISTS mv_daily_company_wellness AS
SELECT
    u.company_id,
    DATE(bc.checkin_timestamp) AS aggregate_date,
    COUNT(DISTINCT u.id) AS active_users,
    AVG(bc.energy_level) AS avg_energy_level,
    AVG(bc.stress_level) AS avg_stress_level,
    COUNT(bc.id) AS total_checkins
FROM baseline_checkins bc
INNER JOIN users u ON bc.user_id = u.id
GROUP BY u.company_id, DATE(bc.checkin_timestamp);

CREATE UNIQUE INDEX IF NOT EXISTS idx_mv_daily_wellness 
ON mv_daily_company_wellness (company_id, aggregate_date);

-- ==========================================
-- 11. Helper Functions for Dynamic Calculations
-- ==========================================

-- Function to calculate overall wellness score
CREATE OR REPLACE FUNCTION calculate_wellness_score(
    p_energy INTEGER,
    p_stress INTEGER,
    p_sentiment_score DECIMAL DEFAULT 0
) RETURNS DECIMAL AS $$
BEGIN
    RETURN ROUND(
        ((p_energy * 0.35) + ((10 - p_stress) * 0.35) + ((p_sentiment_score + 1) * 15))::numeric,
        2
    );
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Function to get user's latest check-in
CREATE OR REPLACE FUNCTION get_latest_checkin(p_user_id INTEGER)
RETURNS TABLE (
    checkin_time TIMESTAMPTZ,
    energy INTEGER,
    stress INTEGER,
    wellness_score DECIMAL
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        bc.checkin_timestamp,
        bc.energy_level,
        bc.stress_level,
        calculate_wellness_score(bc.energy_level, bc.stress_level, 0)
    FROM baseline_checkins bc
    WHERE bc.user_id = p_user_id
    ORDER BY bc.checkin_timestamp DESC
    LIMIT 1;
END;
$$ LANGUAGE plpgsql STABLE;