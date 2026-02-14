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

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    company_id INTEGER REFERENCES companies(id) ON DELETE CASCADE,
    email VARCHAR(255) UNIQUE NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    date_joined TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    last_login TIMESTAMP
);

-- ==========================================
-- 2. Wellness Tracker (Raw Data)
-- ==========================================

CREATE TABLE physical_activities (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    steps_count INTEGER DEFAULT 0,
    calories_burned INTEGER DEFAULT 0,
    avg_bpm INTEGER,
    active_minutes INTEGER DEFAULT 0,
    UNIQUE(user_id, date)
);

CREATE TABLE daily_wellness_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    mood_score INTEGER,          -- Scale 1-10
    energy_score INTEGER,        -- Scale 1-10
    sleep_quality_score INTEGER, -- Scale 1-10
    sleep_hours DECIMAL(4,1),
    wellness_score INTEGER,      -- Overall calc
    journal_entry TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, date)
);

-- ==========================================
-- 3. Habits & Goals
-- ==========================================

CREATE TABLE habit_definitions (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(50), -- e.g. 'Hydration', 'Mindfulness'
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
    status VARCHAR(50), -- e.g. 'Completed', 'Skipped'
    UNIQUE(user_habit_id, completion_date)
);

-- ==========================================
-- 4. Learning & Events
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
    event_type VARCHAR(50), -- 'Workshop', 'Seminar'
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP
);

CREATE TABLE event_interactions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    event_id INTEGER REFERENCES events(id) ON DELETE CASCADE,
    viewed_at TIMESTAMP,
    rsvp_status VARCHAR(50), -- 'Going', 'Maybe', 'Not Going'
    attended BOOLEAN DEFAULT FALSE
);

-- ==========================================
-- 5. Community & Support
-- ==========================================

CREATE TABLE content_topics (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL -- e.g. 'Mental Health', 'Exercise'
);

CREATE TABLE community_posts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    topic_id INTEGER REFERENCES content_topics(id) ON DELETE SET NULL,
    title VARCHAR(255),
    body TEXT,
    post_type VARCHAR(50), -- 'Question', 'Success Story'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE post_interactions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    post_id INTEGER REFERENCES community_posts(id) ON DELETE CASCADE,
    interaction_type VARCHAR(20), -- 'Like', 'Comment'
    comment_body TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE appointments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    provider_name VARCHAR(100),
    appointment_type VARCHAR(50), -- 'Therapy', 'Nutritionist'
    scheduled_for TIMESTAMP NOT NULL,
    status VARCHAR(50), -- 'Scheduled', 'Completed'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE ai_chat_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP,
    detected_topic VARCHAR(100), -- Supports Theme Filtering
    message_count INTEGER DEFAULT 0
);

-- ==========================================
-- 6. Analytics Aggregates (For Dashboard)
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