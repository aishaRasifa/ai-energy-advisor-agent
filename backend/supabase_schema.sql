-- Create energy_conversations table in Supabase
CREATE TABLE IF NOT EXISTS energy_conversations (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_name VARCHAR(255) NOT NULL,
    monthly_units INTEGER NOT NULL,
    energy_query TEXT NOT NULL,
    category VARCHAR(50) NOT NULL CHECK (category IN ('home_energy_agent', 'high_consumption_agent', 'renewable_energy_agent')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create index on category for faster queries
CREATE INDEX IF NOT EXISTS idx_energy_conversations_category ON energy_conversations(category);

-- Create index on created_at for time-based queries
CREATE INDEX IF NOT EXISTS idx_energy_conversations_created_at ON energy_conversations(created_at);
