-- AI Video Pipeline — PostgreSQL initialization script
-- This runs on first container start only.
-- Actual schema is managed by Alembic migrations in the backend.

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create the database if running in a raw PostgreSQL instance
-- (Docker Compose POSTGRES_DB handles this, but useful for manual setup)
-- CREATE DATABASE videopipeline;

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE videopipeline TO "user";

-- Log initialization
DO $$
BEGIN
  RAISE NOTICE 'AI Video Pipeline database initialized successfully at %', now();
END $$;
