-- =============================================================
-- Commercial Contract Dispute Risk Analytics
-- Step 1: Create the contract_disputes table
-- =============================================================

CREATE DATABASE IF NOT EXISTS contract_risk_analytics;
USE contract_risk_analytics;

DROP TABLE IF EXISTS contract_disputes;

CREATE TABLE contract_disputes (
    contract_id         VARCHAR(50)     PRIMARY KEY,
    contract_type       VARCHAR(100)    NOT NULL,
    contract_value      DECIMAL(14,2)   NOT NULL,
    payment_delay       INT             DEFAULT 0,
    breach_history      VARCHAR(10)     DEFAULT 'No',
    dispute_status      VARCHAR(10)     DEFAULT 'No',
    risk_category       VARCHAR(20)     DEFAULT 'Low',
    contract_duration   INT             DEFAULT 0,
    party_type          VARCHAR(50)     DEFAULT 'Unknown',
    region              VARCHAR(100)    DEFAULT 'Unknown',
    jurisdiction        VARCHAR(100)    DEFAULT 'Unknown',
    start_date          DATE,
    end_date            DATE
);

-- Validate import
SELECT COUNT(*) AS total_contracts FROM contract_disputes;
