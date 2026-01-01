-- Database Setup Script
-- 1. Create Blotter Table
CREATE TABLE IF NOT EXISTS trades_blotter (
    trade_id VARCHAR(50) PRIMARY KEY,
    trade_date DATE NOT NULL,
    commodity VARCHAR(50) NOT NULL,
    quantity NUMERIC(15, 2) NOT NULL,
    unit VARCHAR(20) NOT NULL,
    price NUMERIC(15, 2) NOT NULL,
    counterparty VARCHAR(100) NOT NULL,
    country VARCHAR(50) NOT NULL,
    currency VARCHAR(10) NOT NULL
);

-- 2. Create Confirmation Table (External Data)
CREATE TABLE IF NOT EXISTS trades_confirmation (
    trade_id VARCHAR(50) PRIMARY KEY,
    trade_date DATE NOT NULL,
    commodity VARCHAR(50) NOT NULL,
    quantity NUMERIC(15, 2) NOT NULL,
    unit VARCHAR(20) NOT NULL,
    price NUMERIC(15, 2) NOT NULL,
    counterparty VARCHAR(100) NOT NULL,
    country VARCHAR(50) NOT NULL,
    currency VARCHAR(10) NOT NULL
);

-- 3. Clear existing data
TRUNCATE TABLE trades_blotter, trades_confirmation;

-- 4. Generate Blotter Data (Base)
INSERT INTO trades_blotter (
    trade_id, trade_date, commodity, quantity, unit, price, counterparty, country, currency
)
SELECT
    'T-' || (100000 + gs) AS trade_id,
    DATE '2024-01-01' + (floor(random() * 90) || ' days')::INTERVAL AS trade_date,
    c.commodity,
    round((random() * 9900 + 100)::numeric, 2) AS quantity,
    c.unit,
    round(
        (random() * 2450 + 50)::numeric * 
        CASE co.currency
            WHEN 'INR' THEN 83.0 WHEN 'USD' THEN 1.0 WHEN 'CNY' THEN 7.2
            WHEN 'AED' THEN 3.67 WHEN 'SAR' THEN 3.75 WHEN 'RUB' THEN 92.0
            WHEN 'EUR' THEN 0.92 WHEN 'CHF' THEN 0.90 ELSE 1.0
        END, 
    2) AS price,
    cp.counterparty,
    co.country,
    co.currency
FROM generate_series(1, 1000) gs -- 1000 Trades for testing
CROSS JOIN LATERAL (
    SELECT commodity, unit FROM (VALUES
        ('Brent Crude', 'bbl'), ('WTI Crude', 'bbl'), ('Gold', 'oz'), ('Silver', 'oz'),
        ('Copper', 'MT'), ('Soybeans', 'MT'), ('Corn', 'MT'), ('Steel Scrap', 'MT')
    ) AS t(commodity, unit) ORDER BY random() LIMIT 1
) c
CROSS JOIN LATERAL (
    SELECT counterparty FROM (VALUES
        ('Glencore'), ('Trafigura'), ('Vitol'), ('Cargill'), ('Mercuria'), ('Gunvor')
    ) AS t(counterparty) ORDER BY random() LIMIT 1
) cp
CROSS JOIN LATERAL (
    SELECT country, currency FROM (VALUES
        ('India', 'INR'), ('USA', 'USD'), ('China', 'CNY'), ('UAE', 'AED'), ('Germany', 'EUR')
    ) AS t(country, currency) ORDER BY random() LIMIT 1
) co;

-- 5. Generate Confirmation Data (With Breaks)

-- A. Perfect Matches (80% of Blotter) - Rows 1 to 800
INSERT INTO trades_confirmation
SELECT * FROM trades_blotter
WHERE trade_id <= 'T-100800';

-- B. Price Breaks (10% of Blotter) - Rows 801 to 900
INSERT INTO trades_confirmation
SELECT 
    trade_id, trade_date, commodity, quantity, unit, 
    price * 1.05 AS price, -- 5% Price Discrepancy
    counterparty, country, currency
FROM trades_blotter
WHERE trade_id > 'T-100800' AND trade_id <= 'T-100900';

-- C. Quantity Breaks (5% of Blotter) - Rows 901 to 950
INSERT INTO trades_confirmation
SELECT 
    trade_id, trade_date, commodity, 
    quantity + 10 AS quantity, -- Qty Discrepancy
    unit, price, counterparty, country, currency
FROM trades_blotter
WHERE trade_id > 'T-100900' AND trade_id <= 'T-100950';

-- D. Missing in Confirmation (Leaving out Rows 951-1000)
-- These rows exist in Blotter but won't be in Confirmation table.

-- E. Missing in Blotter (Extra rows in Confirmation)
INSERT INTO trades_confirmation (
    trade_id, trade_date, commodity, quantity, unit, price, counterparty, country, currency
)
SELECT
    'EXT-' || gs AS trade_id,
    DATE '2024-02-01', 'Gold', 100, 'oz', 2000, 'Investec', 'USA', 'USD'
FROM generate_series(1, 50) gs;

-- Verification
SELECT 'Blotter Count' as type, count(*) FROM trades_blotter
UNION ALL
SELECT 'Confirmation Count', count(*) FROM trades_confirmation;
