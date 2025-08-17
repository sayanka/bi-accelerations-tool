-- BI Accelerations Tool Database Initialization Script
-- This script creates the initial database structure and sample data

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create database if it doesn't exist
-- Note: This should be run as a superuser or the database should be created manually

-- Set timezone
SET timezone = 'UTC';

-- Create schema for better organization
CREATE SCHEMA IF NOT EXISTS bi_accelerations;

-- Set search path
SET search_path TO bi_accelerations, public;

-- Create tables (these will be created by SQLAlchemy, but here's the structure for reference)
-- The actual table creation is handled by the FastAPI application using SQLAlchemy models

-- Sample data insertion (optional)
-- This can be used to populate the database with initial data

-- Create a default admin user (password should be hashed in production)
-- INSERT INTO users (id, username, email, hashed_password, is_active, created_at, updated_at)
-- VALUES (
--     uuid_generate_v4(),
--     'admin',
--     'admin@biaccelerations.com',
--     '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/vHhHhHh', -- 'admin123'
--     true,
--     NOW(),
--     NOW()
-- );

-- Create sample test data types
-- INSERT INTO test_data (id, name, data_type, data_schema, sample_data, environment, is_active, created_by, created_at, updated_at)
-- VALUES (
--     uuid_generate_v4(),
--     'Sample User Data',
--     'user',
--     '{"type": "object", "properties": {"id": {"type": "integer"}, "name": {"type": "string"}, "email": {"type": "string"}}}',
--     '[{"id": 1, "name": "John Doe", "email": "john@example.com"}]',
--     'test',
--     true,
--     (SELECT id FROM users WHERE username = 'admin'),
--     NOW(),
--     NOW()
-- );

-- Grant permissions
GRANT ALL PRIVILEGES ON SCHEMA bi_accelerations TO bi_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA bi_accelerations TO bi_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA bi_accelerations TO bi_user;

-- Set default privileges for future tables
ALTER DEFAULT PRIVILEGES IN SCHEMA bi_accelerations GRANT ALL ON TABLES TO bi_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA bi_accelerations GRANT ALL ON SEQUENCES TO bi_user;

-- Create indexes for better performance (these will be created by SQLAlchemy, but here's the structure)
-- CREATE INDEX IF NOT EXISTS idx_test_cases_created_by ON test_cases(created_by);
-- CREATE INDEX IF NOT EXISTS idx_test_executions_test_case_id ON test_executions(test_case_id);
-- CREATE INDEX IF NOT EXISTS idx_test_executions_status ON test_executions(status);
-- CREATE INDEX IF NOT EXISTS idx_test_executions_created_at ON test_executions(created_at);
-- CREATE INDEX IF NOT EXISTS idx_test_data_data_type ON test_data(data_type);
-- CREATE INDEX IF NOT EXISTS idx_test_data_environment ON test_data(environment);
-- CREATE INDEX IF NOT EXISTS idx_ai_conversations_user_id ON ai_conversations(user_id);
-- CREATE INDEX IF NOT EXISTS idx_ai_conversations_session_id ON ai_conversations(session_id);

-- Create views for common queries
CREATE OR REPLACE VIEW test_execution_summary AS
SELECT 
    tc.name as test_case_name,
    tc.test_type,
    tc.priority,
    te.status,
    te.start_time,
    te.end_time,
    te.duration,
    te.environment
FROM test_cases tc
LEFT JOIN test_executions te ON tc.id = te.test_case_id
WHERE te.created_at >= CURRENT_DATE - INTERVAL '30 days';

-- Create view for test coverage analysis
CREATE OR REPLACE VIEW test_coverage_analysis AS
SELECT 
    tc.test_type,
    COUNT(*) as total_test_cases,
    COUNT(CASE WHEN tc.status = 'active' THEN 1 END) as active_test_cases,
    COUNT(CASE WHEN tc.status = 'inactive' THEN 1 END) as inactive_test_cases
FROM test_cases tc
GROUP BY tc.test_type;

-- Grant permissions on views
GRANT SELECT ON test_execution_summary TO bi_user;
GRANT SELECT ON test_coverage_analysis TO bi_user;

-- Create functions for common operations
CREATE OR REPLACE FUNCTION get_test_execution_stats(
    p_start_date DATE DEFAULT CURRENT_DATE - INTERVAL '7 days',
    p_end_date DATE DEFAULT CURRENT_DATE
)
RETURNS TABLE(
    total_executions BIGINT,
    passed_executions BIGINT,
    failed_executions BIGINT,
    success_rate NUMERIC(5,2)
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(*)::BIGINT as total_executions,
        COUNT(CASE WHEN te.status = 'passed' THEN 1 END)::BIGINT as passed_executions,
        COUNT(CASE WHEN te.status = 'failed' THEN 1 END)::BIGINT as failed_executions,
        ROUND(
            (COUNT(CASE WHEN te.status = 'passed' THEN 1 END)::NUMERIC / COUNT(*)::NUMERIC) * 100, 2
        ) as success_rate
    FROM test_executions te
    WHERE te.created_at::DATE BETWEEN p_start_date AND p_end_date;
END;
$$ LANGUAGE plpgsql;

-- Grant execute permission on function
GRANT EXECUTE ON FUNCTION get_test_execution_stats(DATE, DATE) TO bi_user;

-- Create a function to clean up old test executions
CREATE OR REPLACE FUNCTION cleanup_old_test_executions(
    p_days_to_keep INTEGER DEFAULT 90
)
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM test_executions 
    WHERE created_at < CURRENT_DATE - INTERVAL '1 day' * p_days_to_keep;
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- Grant execute permission on cleanup function
GRANT EXECUTE ON FUNCTION cleanup_old_test_executions(INTEGER) TO bi_user;

-- Insert sample data for development/testing
DO $$
DECLARE
    admin_user_id UUID;
BEGIN
    -- Create admin user if it doesn't exist
    INSERT INTO users (id, username, email, hashed_password, is_active, created_at, updated_at)
    VALUES (
        uuid_generate_v4(),
        'admin',
        'admin@biaccelerations.com',
        '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/vHhHhHh', -- 'admin123'
        true,
        NOW(),
        NOW()
    )
    ON CONFLICT (username) DO NOTHING
    RETURNING id INTO admin_user_id;
    
    -- Create sample test cases if they don't exist
    INSERT INTO test_cases (id, name, description, test_type, priority, status, created_by, created_at, updated_at)
    VALUES 
        (uuid_generate_v4(), 'Login Test', 'Test user login functionality', 'ui', 'high', 'active', admin_user_id, NOW(), NOW()),
        (uuid_generate_v4(), 'API Health Check', 'Test API endpoint health', 'api', 'medium', 'active', admin_user_id, NOW(), NOW()),
        (uuid_generate_v4(), 'Performance Test', 'Test application performance under load', 'performance', 'low', 'draft', admin_user_id, NOW(), NOW())
    ON CONFLICT DO NOTHING;
    
    -- Create sample test data if it doesn't exist
    INSERT INTO test_data (id, name, data_type, data_schema, sample_data, environment, is_active, created_by, created_at, updated_at)
    VALUES (
        uuid_generate_v4(),
        'Sample User Data',
        'user',
        '{"type": "object", "properties": {"id": {"type": "integer"}, "name": {"type": "string"}, "email": {"type": "string"}}}',
        '[{"id": 1, "name": "John Doe", "email": "john@example.com"}, {"id": 2, "name": "Jane Smith", "email": "jane@example.com"}]',
        'test',
        true,
        admin_user_id,
        NOW(),
        NOW()
    )
    ON CONFLICT DO NOTHING;
    
END $$;

-- Log completion
DO $$
BEGIN
    RAISE NOTICE 'BI Accelerations Tool database initialization completed successfully';
    RAISE NOTICE 'Default admin user created: admin/admin123';
    RAISE NOTICE 'Sample test cases and test data created';
END $$;
