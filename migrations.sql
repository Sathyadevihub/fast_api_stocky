-- Run this on PostgreSQL to create the schema

CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT,
    email TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS rewards (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    symbol TEXT NOT NULL,
    quantity NUMERIC(18,6) NOT NULL CHECK (quantity >= 0),
    reward_timestamp TIMESTAMPTZ NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    idempotency_key TEXT, -- to avoid duplicate/replay
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_rewards_user_timestamp ON rewards(user_id, reward_timestamp);
CREATE INDEX IF NOT EXISTS idx_rewards_idempotency ON rewards(idempotency_key);

-- Simple double-entry ledger
CREATE TABLE IF NOT EXISTS ledger (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    reward_id UUID REFERENCES rewards(id) ON DELETE SET NULL,
    account TEXT NOT NULL, -- e.g., 'stock_inventory:RELIANCE', 'cash:INR', 'fees:brokerage'
    change_amount NUMERIC(18,6) NOT NULL, -- positive or negative
    currency TEXT NOT NULL, -- 'SHARES' or 'INR'
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_ledger_reward ON ledger(reward_id);
