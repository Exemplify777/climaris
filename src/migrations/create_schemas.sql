-- Create schemas for Climaris data architecture
-- This script creates the medallion architecture schemas

-- Bronze layer - Raw data ingestion
CREATE SCHEMA IF NOT EXISTS bronze;

-- Silver layer - Cleaned and validated data
CREATE SCHEMA IF NOT EXISTS silver;

-- Gold layer - Business-ready aggregated data
CREATE SCHEMA IF NOT EXISTS gold;

-- ML layer - Machine learning models and predictions
CREATE SCHEMA IF NOT EXISTS ml;

-- Monitoring layer - System monitoring and logs
CREATE SCHEMA IF NOT EXISTS monitoring;

-- Authentication layer - User management
CREATE SCHEMA IF NOT EXISTS auth;

-- Grant permissions
GRANT USAGE ON SCHEMA bronze TO climaris;
GRANT USAGE ON SCHEMA silver TO climaris;
GRANT USAGE ON SCHEMA gold TO climaris;
GRANT USAGE ON SCHEMA ml TO climaris;
GRANT USAGE ON SCHEMA monitoring TO climaris;
GRANT USAGE ON SCHEMA auth TO climaris;

-- Grant table permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA bronze TO climaris;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA silver TO climaris;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA gold TO climaris;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA ml TO climaris;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA monitoring TO climaris;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA auth TO climaris;

-- Grant sequence permissions
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA bronze TO climaris;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA silver TO climaris;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA gold TO climaris;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA ml TO climaris;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA monitoring TO climaris;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA auth TO climaris;
