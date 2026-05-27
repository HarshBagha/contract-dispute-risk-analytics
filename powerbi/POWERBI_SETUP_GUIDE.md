# Power BI Dashboard Setup Guide

## Commercial Contract Dispute Risk Analytics

---

## 1. Import Data

1. Open **Power BI Desktop**
2. Click **Get Data → Text/CSV**
3. Navigate to: `contract-dispute-risk-analytics\data\processed\contract_disputes_clean.csv`
4. Click **Load**

---

## 2. Data Modeling (Optional)

No relationships needed — this is a single flat table.

If you load the raw CSV, apply these **Transformations** in Power Query:

| Transformation | How |
|----------------|-----|
| Set `contract_id` as Text | Ensure no numeric conversion |
| Set `contract_value` as Decimal | Transform → Data Type → Decimal Number |
| Set `start_date` / `end_date` as Date | Transform → Data Type → Date |
| Create `delay_bucket` column | See DAX below |
| Create `duration_bucket` column | See DAX below |

---

## 3. DAX Measures

Create these **Measures** in Power BI (Modeling → New Measure):

### Core KPIs

```dax
Total Contracts = COUNTROWS(contract_disputes_clean)

Disputed Contracts = CALCULATE(
    COUNTROWS(contract_disputes_clean),
    contract_disputes_clean[dispute_status] = "Yes"
)

Dispute Rate % = DIVIDE([Disputed Contracts], [Total Contracts], 0) * 100

Avg Contract Value = AVERAGE(contract_disputes_clean[contract_value])

Value at Risk = CALCULATE(
    SUM(contract_disputes_clean[contract_value]),
    contract_disputes_clean[risk_category] = "High"
)

High Risk Contracts = CALCULATE(
    COUNTROWS(contract_disputes_clean),
    contract_disputes_clean[risk_category] = "High"
)
```

### Calculated Columns (in Power Query or DAX)

```dax
Delay Bucket = SWITCH(
    TRUE(),
    contract_disputes_clean[payment_delay] = 0, "No Delay",
    contract_disputes_clean[payment_delay] >= 1 && contract_disputes_clean[payment_delay] <= 15, "1-15 days",
    contract_disputes_clean[payment_delay] >= 16 && contract_disputes_clean[payment_delay] <= 30, "16-30 days",
    contract_disputes_clean[payment_delay] >= 31 && contract_disputes_clean[payment_delay] <= 60, "31-60 days",
    "60+ days"
)

Duration Bucket = SWITCH(
    TRUE(),
    contract_disputes_clean[contract_duration] <= 180, "0-6 months",
    contract_disputes_clean[contract_duration] <= 365, "6-12 months",
    contract_disputes_clean[contract_duration] <= 730, "1-2 years",
    "2+ years"
)

Value Quartile = PERCENTILEX.INC(
    contract_disputes_clean,
    contract_disputes_clean[contract_value],
    0.25
)
```

---

## 4. Dashboard Layout (4 Pages)

### Page 1: Executive Summary

| Visual Type | Field / Measure |
|-------------|----------------|
| Card | [Total Contracts] |
| Card | [Dispute Rate %] (format: 0.0%) |
| Card | [High Risk Contracts] |
| Card | [Value at Risk] (format: $0.0M) |
| Donut Chart | risk_category by count |
| Clustered Bar | contract_type by [Dispute Rate %] |
| Table | Top 10: contract_id, contract_value, risk_category, dispute_status, payment_delay |

### Page 2: Risk Factor Analysis

| Visual Type | Field / Measure |
|-------------|----------------|
| Stacked Bar | contract_type → dispute_status (count) |
| Clustered Bar | delay_bucket by [Dispute Rate %] |
| Clustered Bar | breach_history by [Dispute Rate %] |
| Clustered Bar | party_type by [Dispute Rate %] |
| Slicer | region (drop-down) |
| Slicer | contract_type (drop-down) |

### Page 3: Financial Impact

| Visual Type | Field / Measure |
|-------------|----------------|
| Box & Whisker | risk_category by contract_value |
| Stacked Bar | risk_category by SUM(contract_value) |
| Scatter | X: payment_delay, Y: contract_value, Legend: risk_category |
| Table | High-risk contracts: contract_id, party_type, contract_value, payment_delay |
| KPI | [Value at Risk] vs previous period |

### Page 4: Recommendations & Insights

Use **Text Box** visuals with these insights:

1. **Payment Delay Impact** — Contracts with delays >60 days show significantly higher dispute rates. Monitor aging receivables.
2. **High-Value Contracts** — Top-quartile contracts are more frequently disputed. Implement tiered approval workflows.
3. **Breach History** — Parties with prior breach history are higher risk. Conduct enhanced due diligence.
4. **Contract Type** — Construction and Loan contracts have elevated risk. Review templates and legal language.
5. **Regional Patterns** — Certain regions show higher dispute propensity. Consider local legal counsel.

---

## 5. Formatting Tips

- **Theme**: Use a clean theme (e.g., "Executive" or custom with navy/white)
- **Colors**:
  - High Risk: #e74c3c (red)
  - Medium Risk: #f39c12 (amber)
  - Low Risk: #2ecc71 (green)
- **Data labels**: Show on all bar/column charts
- **Tooltips**: Add page tooltips with extra context (e.g., contract count)
- **Bookmarks**: Create bookmarks for filtered views (e.g., "View: High Risk Only")

---

## 6. Publish & Share

1. **Save** the .pbix file to: `contract-dispute-risk-analytics\powerbi\`
2. **Publish** to Power BI Service (requires license)
3. Create a **Dashboard** with pinned tiles from your report
4. Set up **Scheduled Refresh** if connecting to live data
5. Share via Power BI App or direct report sharing

---

## 7. Resume Bullet Point

> *Analyzed civil and commercial contract dispute data using SQL, Python, and Power BI to identify dispute risk patterns. Created KPIs such as dispute rate, value at risk, high-risk contract count, and payment-delay impact. Built an interactive dashboard to support contract monitoring and legal risk reduction decisions.*
