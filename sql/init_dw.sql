-- Create Schemas to organize our data lifecycle
CREATE SCHEMA IF NOT EXISTS gold;

-- 1. Dimension: Plans
-- Holds the product details. Small table, changes rarely.
CREATE TABLE IF NOT EXISTS gold.dim_plans (
    plan_id VARCHAR(50) PRIMARY KEY,
    plan_name VARCHAR(100),
    plan_type VARCHAR(20), -- 'Voice' or 'Data'
    plan_monthly_price DECIMAL(10, 2),
    plan_limit INT
);

-- 2. Dimension: Customers
-- Holds customer profile info.
CREATE TABLE IF NOT EXISTS gold.dim_customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    country VARCHAR(50),
    signup_date DATE
);

-- 3. Dimension: Subscriptions
-- Links customers to plans with time bounds.
CREATE TABLE IF NOT EXISTS gold.dim_subscriptions (
    subscription_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50), -- Foreign Key to dim_customers
    plan_id VARCHAR(50),     -- Foreign Key to dim_plans
    start_date DATE,
    end_date DATE,
    status VARCHAR(20)       -- 'Active' or 'Inactive'
);

-- 4. Dimension: Date (Time)
-- Essential for "Monthly Churn" or "Daily Revenue" queries.
CREATE TABLE IF NOT EXISTS gold.dim_date (
    date_key DATE PRIMARY KEY,
    year INT,
    month INT,
    day INT,
    quarter INT,
    week_of_year INT,
    is_weekend BOOLEAN
);

-- 5. Fact: Daily Usage
-- The central table linking everything together.
CREATE TABLE IF NOT EXISTS gold.fact_daily_usage (
    usage_id SERIAL PRIMARY KEY,
    subscription_id VARCHAR(50), -- Link to Subscription Dim
    customer_id VARCHAR(50),     -- Link to Customer Dim
    plan_id VARCHAR(50),         -- Link to Plan Dim
    date_key DATE,               -- Link to Date Dim
    
    -- Metrics
    data_used_mb DECIMAL(10, 2),
    voice_minutes_used INT,
    sms_sent INT,
    
    -- Derived Business Metrics (Calculated in Silver/Gold Layer)
    revenue_cost DECIMAL(10, 2) DEFAULT 0.0
);

-- Safe Constraint Addition
-- This PL/SQL block checks if the constraint exists before trying to add it.
-- This prevents "DuplicateObject" errors when the DAG runs multiple times.
DO $$
BEGIN
    -- FK for Subscription
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'fk_sub') THEN
        ALTER TABLE gold.fact_daily_usage 
        ADD CONSTRAINT fk_sub FOREIGN KEY (subscription_id) REFERENCES gold.dim_subscriptions(subscription_id);
    END IF;

    -- FK for Customer
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'fk_cust') THEN
        ALTER TABLE gold.fact_daily_usage 
        ADD CONSTRAINT fk_cust FOREIGN KEY (customer_id) REFERENCES gold.dim_customers(customer_id);
    END IF;

    -- FK for Plan
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'fk_plan') THEN
        ALTER TABLE gold.fact_daily_usage 
        ADD CONSTRAINT fk_plan FOREIGN KEY (plan_id) REFERENCES gold.dim_plans(plan_id);
    END IF;
END $$;