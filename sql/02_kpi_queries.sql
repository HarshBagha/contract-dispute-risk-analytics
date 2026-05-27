-- =============================================================
-- Commercial Contract Dispute Risk Analytics
-- Step 2: KPI Queries
-- =============================================================

USE contract_risk_analytics;

-- 1. Total Contracts
SELECT COUNT(*) AS total_contracts FROM contract_disputes;

-- 2. Disputed Contracts Count
SELECT COUNT(*) AS disputed_contracts
FROM contract_disputes
WHERE dispute_status = 'Yes';

-- 3. Dispute Rate (%)
SELECT
    ROUND(
        COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END) * 100.0 / COUNT(*), 2
    ) AS dispute_rate_pct
FROM contract_disputes;

-- 4. Average Contract Value
SELECT ROUND(AVG(contract_value), 2) AS avg_contract_value
FROM contract_disputes;

-- 5. Value at Risk (sum of high-risk contract values)
SELECT ROUND(SUM(contract_value), 2) AS value_at_risk
FROM contract_disputes
WHERE risk_category = 'High';

-- 6. High-Risk Contracts Count
SELECT COUNT(*) AS high_risk_contracts
FROM contract_disputes
WHERE risk_category = 'High';

-- 7. All KPIs in one row
SELECT
    COUNT(*)                                                    AS total_contracts,
    COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)         AS disputed_contracts,
    ROUND(COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)
        * 100.0 / COUNT(*), 2)                                 AS dispute_rate_pct,
    ROUND(AVG(contract_value), 2)                              AS avg_contract_value,
    ROUND(SUM(CASE WHEN risk_category = 'High'
        THEN contract_value ELSE 0 END), 2)                    AS value_at_risk,
    COUNT(CASE WHEN risk_category = 'High' THEN 1 END)         AS high_risk_contracts
FROM contract_disputes;
