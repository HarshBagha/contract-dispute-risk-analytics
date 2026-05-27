-- =============================================================
-- Commercial Contract Dispute Risk Analytics
-- Step 3: Risk Factor Analysis Queries
-- =============================================================

USE contract_risk_analytics;

-- 1. Dispute Rate by Contract Type
SELECT
    contract_type,
    COUNT(*)                                                    AS total,
    COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)         AS disputed,
    ROUND(COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)
        * 100.0 / COUNT(*), 2)                                 AS dispute_rate_pct
FROM contract_disputes
GROUP BY contract_type
ORDER BY dispute_rate_pct DESC;

-- 2. Dispute Rate by Payment Delay Buckets
SELECT
    CASE
        WHEN payment_delay = 0 THEN 'No Delay'
        WHEN payment_delay BETWEEN 1 AND 15 THEN '1-15 days'
        WHEN payment_delay BETWEEN 16 AND 30 THEN '16-30 days'
        WHEN payment_delay BETWEEN 31 AND 60 THEN '31-60 days'
        ELSE '60+ days'
    END AS delay_bucket,
    COUNT(*)                                                    AS total,
    COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)         AS disputed,
    ROUND(COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)
        * 100.0 / COUNT(*), 2)                                 AS dispute_rate_pct
FROM contract_disputes
GROUP BY delay_bucket
ORDER BY dispute_rate_pct DESC;

-- 3. Dispute Rate by Contract Value Quartiles
WITH value_quartiles AS (
    SELECT
        contract_value,
        dispute_status,
        NTILE(4) OVER (ORDER BY contract_value) AS value_quartile
    FROM contract_disputes
)
SELECT
    CONCAT('Q', value_quartile) AS value_quartile,
    COUNT(*)                                                    AS total,
    COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)         AS disputed,
    ROUND(COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)
        * 100.0 / COUNT(*), 2)                                 AS dispute_rate_pct
FROM value_quartiles
GROUP BY value_quartile
ORDER BY value_quartile;

-- 4. Dispute Rate by Breach History
SELECT
    breach_history,
    COUNT(*)                                                    AS total,
    COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)         AS disputed,
    ROUND(COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)
        * 100.0 / COUNT(*), 2)                                 AS dispute_rate_pct
FROM contract_disputes
GROUP BY breach_history;

-- 5. Dispute Rate by Party Type
SELECT
    party_type,
    COUNT(*)                                                    AS total,
    COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)         AS disputed,
    ROUND(COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)
        * 100.0 / COUNT(*), 2)                                 AS dispute_rate_pct
FROM contract_disputes
GROUP BY party_type
ORDER BY dispute_rate_pct DESC;

-- 6. Dispute Rate by Region
SELECT
    region,
    COUNT(*)                                                    AS total,
    COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)         AS disputed,
    ROUND(COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)
        * 100.0 / COUNT(*), 2)                                 AS dispute_rate_pct
FROM contract_disputes
GROUP BY region
ORDER BY dispute_rate_pct DESC;

-- 7. Risk Category Distribution
SELECT
    risk_category,
    COUNT(*)                                                    AS count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM contract_disputes), 2) AS pct,
    ROUND(SUM(contract_value), 2)                              AS total_value,
    ROUND(AVG(contract_value), 2)                              AS avg_value
FROM contract_disputes
GROUP BY risk_category
ORDER BY FIELD(risk_category, 'High', 'Medium', 'Low');

-- 8. Top 10 Highest Value Disputed Contracts
SELECT
    contract_id,
    contract_type,
    contract_value,
    payment_delay,
    breach_history,
    risk_category,
    party_type,
    region
FROM contract_disputes
WHERE dispute_status = 'Yes'
ORDER BY contract_value DESC
LIMIT 10;

-- 9. Contract Duration Impact on Disputes
SELECT
    CASE
        WHEN contract_duration <= 180 THEN '0-6 months'
        WHEN contract_duration <= 365 THEN '6-12 months'
        WHEN contract_duration <= 730 THEN '1-2 years'
        ELSE '2+ years'
    END AS duration_bucket,
    COUNT(*)                                                    AS total,
    COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)         AS disputed,
    ROUND(COUNT(CASE WHEN dispute_status = 'Yes' THEN 1 END)
        * 100.0 / COUNT(*), 2)                                 AS dispute_rate_pct
FROM contract_disputes
GROUP BY duration_bucket
ORDER BY dispute_rate_pct DESC;

-- 10. Risk Factor Correlation Summary
SELECT
    ROUND(AVG(payment_delay), 1)                               AS avg_delay_days,
    ROUND(AVG(contract_value), 2)                              AS avg_value,
    ROUND(AVG(contract_duration), 0)                           AS avg_duration_days,
    COUNT(*)                                                    AS total,
    SUM(CASE WHEN breach_history = 'Yes' THEN 1 ELSE 0 END)   AS breach_count,
    SUM(CASE WHEN dispute_status = 'Yes' THEN 1 ELSE 0 END)   AS dispute_count
FROM contract_disputes
GROUP BY risk_category
ORDER BY FIELD(risk_category, 'High', 'Medium', 'Low');
