-- Financial Analytics Database Schema
-- PostgreSQL database schema for the financial dashboard application

-- Create database (run this separately if needed)
-- CREATE DATABASE financial_db;

-- Connect to the database and create tables

-- Market Data Table
CREATE TABLE IF NOT EXISTS market_data (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    open_price DECIMAL(10,2) NOT NULL,
    high_price DECIMAL(10,2) NOT NULL,
    low_price DECIMAL(10,2) NOT NULL,
    close_price DECIMAL(10,2) NOT NULL,
    volume BIGINT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(symbol, timestamp)
);

-- Portfolio Table
CREATE TABLE IF NOT EXISTS portfolio (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    sector VARCHAR(50) NOT NULL,
    shares INTEGER NOT NULL,
    current_price DECIMAL(10,2) NOT NULL,
    value DECIMAL(15,2) NOT NULL,
    change DECIMAL(10,2) NOT NULL,
    change_percent DECIMAL(8,4) NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance optimization
CREATE INDEX IF NOT EXISTS idx_market_data_symbol_timestamp ON market_data(symbol, timestamp);
CREATE INDEX IF NOT EXISTS idx_market_data_timestamp ON market_data(timestamp);
CREATE INDEX IF NOT EXISTS idx_market_data_symbol ON market_data(symbol);

-- Sample data insertion for portfolio
INSERT INTO portfolio (symbol, name, sector, shares, current_price, value, change, change_percent) VALUES
('AAPL', 'Apple Inc.', 'Technology', 100, 150.25, 15025.00, 2.50, 1.69),
('GOOGL', 'Alphabet Inc.', 'Technology', 50, 2800.50, 140025.00, -15.20, -0.54),
('MSFT', 'Microsoft Corporation', 'Technology', 75, 320.75, 24056.25, 3.80, 1.20),
('AMZN', 'Amazon.com Inc.', 'Consumer Cyclical', 25, 3400.00, 85000.00, -25.50, -0.75),
('TSLA', 'Tesla Inc.', 'Consumer Cyclical', 200, 250.50, 50100.00, 12.25, 5.08),
('META', 'Meta Platforms Inc.', 'Communication Services', 80, 320.25, 25620.00, -8.75, -2.66),
('NVDA', 'NVIDIA Corporation', 'Technology', 150, 450.75, 67612.50, 25.50, 6.02),
('NFLX', 'Netflix Inc.', 'Communication Services', 60, 420.50, 25230.00, 5.25, 1.26)
ON CONFLICT (symbol) DO NOTHING;

-- Function to calculate moving average (alternative to Pandas)
CREATE OR REPLACE FUNCTION calculate_moving_average(
    p_symbol VARCHAR(10),
    p_window INTEGER DEFAULT 7
)
RETURNS TABLE (
    timestamp TIMESTAMP,
    close_price DECIMAL(10,2),
    moving_average DECIMAL(10,2)
) AS $$
BEGIN
    RETURN QUERY
    WITH ranked_data AS (
        SELECT 
            timestamp,
            close_price,
            ROW_NUMBER() OVER (ORDER BY timestamp) as rn
        FROM market_data 
        WHERE symbol = p_symbol 
        ORDER BY timestamp
    ),
    moving_avg AS (
        SELECT 
            rd.timestamp,
            rd.close_price,
            AVG(rd.close_price) OVER (
                ORDER BY rd.timestamp 
                ROWS BETWEEN p_window - 1 PRECEDING AND CURRENT ROW
            ) as moving_average
        FROM ranked_data rd
    )
    SELECT 
        timestamp,
        close_price,
        moving_average
    FROM moving_avg
    WHERE moving_average IS NOT NULL
    ORDER BY timestamp;
END;
$$ LANGUAGE plpgsql;

-- Function to get latest market data for all symbols
CREATE OR REPLACE FUNCTION get_latest_market_data()
RETURNS TABLE (
    symbol VARCHAR(10),
    timestamp TIMESTAMP,
    open_price DECIMAL(10,2),
    high_price DECIMAL(10,2),
    low_price DECIMAL(10,2),
    close_price DECIMAL(10,2),
    volume BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        md.symbol,
        md.timestamp,
        md.open_price,
        md.high_price,
        md.low_price,
        md.close_price,
        md.volume
    FROM market_data md
    INNER JOIN (
        SELECT symbol, MAX(timestamp) as max_time
        FROM market_data
        GROUP BY symbol
    ) latest ON md.symbol = latest.symbol AND md.timestamp = latest.max_time
    ORDER BY md.symbol;
END;
$$ LANGUAGE plpgsql;

-- View for portfolio summary
CREATE OR REPLACE VIEW portfolio_summary AS
SELECT 
    symbol,
    name,
    sector,
    shares,
    current_price,
    value,
    change,
    change_percent,
    (value / (SELECT SUM(value) FROM portfolio)) * 100 as allocation_percent
FROM portfolio
ORDER BY value DESC;

-- View for market data summary
CREATE OR REPLACE VIEW market_data_summary AS
SELECT 
    symbol,
    COUNT(*) as data_points,
    MIN(timestamp) as first_record,
    MAX(timestamp) as last_record,
    AVG(close_price) as avg_price,
    MAX(high_price) as max_price,
    MIN(low_price) as min_price,
    SUM(volume) as total_volume
FROM market_data
GROUP BY symbol
ORDER BY symbol;

-- Function to clean old market data (keep last 30 days)
CREATE OR REPLACE FUNCTION cleanup_old_market_data(days_to_keep INTEGER DEFAULT 30)
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM market_data 
    WHERE timestamp < NOW() - INTERVAL '1 day' * days_to_keep;
    
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- Grant permissions (adjust as needed for your setup)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;

-- Analyze tables for query optimization
ANALYZE market_data;
ANALYZE portfolio;