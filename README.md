# Commercial Contract Dispute Risk Analytics

Analyze civil and commercial contract data to identify dispute risk patterns, quantify value at risk, and support data-driven contract monitoring decisions.

## Project Structure

```
contract-dispute-risk-analytics/
├── data/
│   ├── raw/          contract_disputes_raw.csv (generated)
│   └── processed/    contract_disputes_clean.csv (cleaned)
├── scripts/
│   ├── generate_data.py          Synthetic dataset generator
│   ├── eda_risk_analysis.py      Full EDA + 10 static charts
│   └── interactive_dashboard.py  Plotly interactive HTML dashboard
├── sql/
│   ├── 01_create_table.sql       Table DDL
│   ├── 02_kpi_queries.sql        7 KPI queries
│   └── 03_risk_analysis_queries.sql  10 analytical queries
├── outputs/
│   ├── charts/       10 PNG visualizations
│   ├── interactive/  Plotly HTML dashboard (open index.html)
│   ├── powerbi/      Power BI .pbix location
│   └── report/       eda_report.txt + kpi_summary.json
├── powerbi/
│   └── POWERBI_SETUP_GUIDE.md    Full Power BI guide + DAX
└── README.md
```

## How to Run

```bash
# 1. Install dependencies
pip install pandas numpy matplotlib seaborn plotly scipy

# 2. Generate synthetic data (5000 contracts)
python scripts/generate_data.py

# 3. Run EDA & generate 10 chart PNGs
python scripts/eda_risk_analysis.py

# 4. Generate interactive HTML dashboard
python scripts/interactive_dashboard.py
```

## Key KPIs (from analysis)

| KPI | Value |
|-----|-------|
| Total Contracts | 5,000 |
| Dispute Rate | ~16% |
| Avg Contract Value | ~$554K |
| Value at Risk | ~$430M |
| High-Risk Contracts | 290 |

## Key Risk Factors Identified

1. **Breach History** — Prior breach = significantly higher dispute probability
2. **Payment Delay** — Delays >60 days correlate with highest risk
3. **Contract Type** — Construction & Loan contracts show elevated rates
4. **Contract Value** — Higher-value = more disputes
5. **Party Type** — Government & Contractor parties are riskier

## Recommendations

- Monitor contracts with payment delays >30 days
- Implement stricter approval for high-value contracts (>75th percentile)
- Conduct compliance checks on parties with breach history
- Review high-risk contract templates for clarity
- Establish early warning system for long-duration contracts (>2 years)

## SQL & Power BI

- **SQL**: 3 files covering table creation, KPI extraction, and deep-dive risk analysis
- **Power BI**: See `powerbi/POWERBI_SETUP_GUIDE.md` for full setup with DAX measures and 4-page dashboard layout

## Resume Bullet

> Analyzed civil and commercial contract dispute data using SQL, Python, and Power BI to identify dispute risk patterns. Created KPIs such as dispute rate, value at risk, high-risk contract count, and payment-delay impact. Built an interactive dashboard to support contract monitoring and legal risk reduction decisions.
