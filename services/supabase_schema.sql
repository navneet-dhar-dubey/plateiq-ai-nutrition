-- ============================================================
-- AI Nutrition & Meal Planner — Supabase Schema
-- Run this in Supabase → SQL Editor
-- ============================================================

-- Enable UUID extension (already on by default in Supabase)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";


-- ── User Profiles ────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS user_profiles (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL UNIQUE REFERENCES auth.users(id) ON DELETE CASCADE,
    age             INTEGER CHECK (age BETWEEN 10 AND 120),
    gender          TEXT CHECK (gender IN ('male', 'female', 'other')),
    weight_kg       NUMERIC(5, 2),
    height_cm       NUMERIC(5, 2),
    fitness_goal    TEXT CHECK (fitness_goal IN (
                        'weight_loss', 'muscle_gain', 'maintenance',
                        'endurance', 'general_health'
                    )),
    dietary_preferences TEXT[] DEFAULT '{}',   -- e.g. ['vegan', 'keto']
    health_conditions   TEXT[] DEFAULT '{}',   -- e.g. ['diabetes', 'PCOS']
    allergies           TEXT[] DEFAULT '{}',   -- e.g. ['shellfish', 'peanuts']
    calorie_target  INTEGER CHECK (calorie_target BETWEEN 500 AND 10000),
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Auto-update updated_at
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_user_profiles_updated_at
    BEFORE UPDATE ON user_profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- RLS: users can only read/write their own profile
ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own profile"
    ON user_profiles FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own profile"
    ON user_profiles FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own profile"
    ON user_profiles FOR UPDATE
    USING (auth.uid() = user_id);


-- ── Meal Plans ───────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS meal_plans (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    plan        JSONB NOT NULL,              -- full structured plan from Gemini
    request     TEXT,                        -- original user request text
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_meal_plans_user_id ON meal_plans(user_id);
CREATE INDEX idx_meal_plans_created_at ON meal_plans(created_at DESC);

ALTER TABLE meal_plans ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own meal plans"
    ON meal_plans FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own meal plans"
    ON meal_plans FOR INSERT
    WITH CHECK (auth.uid() = user_id);


-- ── Food Logs ────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS food_logs (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    natural_text    TEXT NOT NULL,           -- raw input from user
    parsed_data     JSONB NOT NULL,          -- structured nutrition data from Gemini
    logged_at       TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_food_logs_user_id ON food_logs(user_id);
CREATE INDEX idx_food_logs_logged_at ON food_logs(logged_at DESC);

ALTER TABLE food_logs ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own food logs"
    ON food_logs FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own food logs"
    ON food_logs FOR INSERT
    WITH CHECK (auth.uid() = user_id);


-- ── Q&A History (optional, for future conversation memory) ───

CREATE TABLE IF NOT EXISTS qa_history (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    question    TEXT NOT NULL,
    answer      TEXT NOT NULL,
    context     TEXT,
    asked_at    TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_qa_history_user_id ON qa_history(user_id);

ALTER TABLE qa_history ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own Q&A history"
    ON qa_history FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own Q&A history"
    ON qa_history FOR INSERT
    WITH CHECK (auth.uid() = user_id);
