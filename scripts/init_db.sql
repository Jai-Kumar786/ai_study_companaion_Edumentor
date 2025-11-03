-- Initial database setup script
-- This runs automatically when PostgreSQL container starts

-- Ensure the database exists
SELECT 'CREATE DATABASE edumentor'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'edumentor')\gexec

-- Grant all privileges
GRANT ALL PRIVILEGES ON DATABASE edumentor TO edumentor_user;

-- Connect to the database
\c edumentor

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO edumentor_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO edumentor_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO edumentor_user;

-- Enable extensions if needed
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Log success
SELECT 'Database initialized successfully!' as status;
