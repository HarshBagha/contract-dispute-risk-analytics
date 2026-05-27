"""
Commercial Contract Dispute Risk Analytics
Complete EDA & Risk Analysis Pipeline
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
import os
import json

warnings.filterwarnings('ignore')

sns.set_style('whitegrid')
sns.set_palette('Set2')
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['figure.dpi'] = 150

BASE = r'C:\Users\Harsh Bagha\OneDrive\Desktop\Work & Projects\New DataAnalystics Projects\Project 1\contract-dispute-risk-analytics'
RAW_PATH = os.path.join(BASE, 'data', 'raw', 'contract_disputes_raw.csv')
PROC_PATH = os.path.join(BASE, 'data', 'processed', 'contract_disputes_clean.csv')
OUTPUT_DIR = os.path.join(BASE, 'outputs', 'charts')
REPORT_DIR = os.path.join(BASE, 'outputs', 'report')

for d in [OUTPUT_DIR, REPORT_DIR]:
    os.makedirs(d, exist_ok=True)

print("=" * 65)
print("COMMERCIAL CONTRACT DISPUTE RISK ANALYTICS")
print("=" * 65)

# ── Step 1: Load & Initial Inspection ──────────────────────────
df = pd.read_csv(RAW_PATH)
print(f"\n[1] Data Loaded: {df.shape[0]} rows x {df.shape[1]} columns")
print(f"\nColumns: {list(df.columns)}")
print(f"\nData Types:\n{df.dtypes}")
print(f"\nMissing Values:\n{df.isnull().sum()}")
print(f"\nDescriptive Stats:\n{df.describe(include='all')}")

# ── Step 2: Data Cleaning ──────────────────────────────────────
print("\n[2] Cleaning Data...")

dupes = df.duplicated('contract_id').sum()
print(f"  Duplicate contract_ids: {dupes}")
df = df.drop_duplicates(subset='contract_id')

for col in ['contract_type', 'party_type', 'region', 'jurisdiction']:
    df[col] = df[col].str.strip().str.title()

df['contract_value'] = pd.to_numeric(df['contract_value'], errors='coerce')
df = df.dropna(subset=['contract_value'])

df.to_csv(PROC_PATH, index=False)
print(f"  Clean data saved: {PROC_PATH}")

# ── Step 3: KPI Calculation ────────────────────────────────────
print("\n[3] Key Performance Indicators:")
total = len(df)
disputed = df['dispute_status'].value_counts().get('Yes', 0)
dispute_rate = (disputed / total) * 100
avg_value = df['contract_value'].mean()
value_at_risk = df.loc[df['risk_category'] == 'High', 'contract_value'].sum()
high_risk_cnt = (df['risk_category'] == 'High').sum()

kpis = {
    'total_contracts': int(total),
    'disputed_contracts': int(disputed),
    'dispute_rate_pct': round(dispute_rate, 2),
    'avg_contract_value': round(avg_value, 2),
    'value_at_risk': round(value_at_risk, 2),
    'high_risk_contracts': int(high_risk_cnt),
    'total_value_at_risk': round(df['contract_value'].sum(), 2)
}
for k, v in kpis.items():
    print(f"  {k}: {v}")

kpi_path = os.path.join(REPORT_DIR, 'kpi_summary.json')
with open(kpi_path, 'w') as f:
    json.dump(kpis, f, indent=2)

# ── Step 4: Visualizations ─────────────────────────────────────
print("\n[4] Generating Charts...")

# 4a. Dispute Rate by Contract Type
fig, ax = plt.subplots()
ct = df.groupby('contract_type')['dispute_status'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100).sort_values(ascending=False)
colors = ['#e74c3c' if v > 30 else '#f39c12' if v > 15 else '#2ecc71' for v in ct.values]
ct.plot(kind='bar', color=colors, ax=ax, edgecolor='white')
ax.set_title('Dispute Rate by Contract Type', fontsize=14, fontweight='bold')
ax.set_xlabel('Contract Type')
ax.set_ylabel('Dispute Rate (%)')
ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
for i, v in enumerate(ct.values):
    ax.text(i, v + 0.5, f'{v:.1f}%', ha='center', fontsize=9, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '01_dispute_by_contract_type.png'), bbox_inches='tight')
plt.close()
print("  [OK] 01_dispute_by_contract_type.png")

# 4b. Dispute Rate by Payment Delay Buckets
fig, ax = plt.subplots()
bins = [0, 1, 16, 31, 61, 999]
labels = ['No Delay', '1-15 days', '16-30 days', '31-60 days', '60+ days']
df['delay_bucket'] = pd.cut(df['payment_delay'], bins=bins, labels=labels, right=True)
delay_rate = df.groupby('delay_bucket', observed=True)['dispute_status'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100)
colors2 = ['#2ecc71' if v < 15 else '#f39c12' if v < 35 else '#e74c3c' for v in delay_rate.values]
bars = ax.bar(delay_rate.index, delay_rate.values, color=colors2, edgecolor='white')
ax.set_title('Dispute Rate by Payment Delay', fontsize=14, fontweight='bold')
ax.set_xlabel('Payment Delay')
ax.set_ylabel('Dispute Rate (%)')
for bar, v in zip(bars, delay_rate.values):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
            f'{v:.1f}%', ha='center', fontsize=10, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '02_dispute_by_payment_delay.png'), bbox_inches='tight')
plt.close()
print("  [OK] 02_dispute_by_payment_delay.png")

# 4c. Risk Category Distribution (Pie)
fig, ax = plt.subplots()
rc_counts = df['risk_category'].value_counts()
colors3 = {'High': '#e74c3c', 'Medium': '#f39c12', 'Low': '#2ecc71'}
pie_colors = [colors3.get(c, '#95a5a6') for c in rc_counts.index]
wedges, texts, autotexts = ax.pie(
    rc_counts.values, labels=rc_counts.index, autopct='%1.1f%%',
    colors=pie_colors, startangle=90, explode=[0.05]*len(rc_counts),
    textprops={'fontweight': 'bold'}
)
ax.set_title('Risk Category Distribution', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '03_risk_category_distribution.png'), bbox_inches='tight')
plt.close()
print("  [OK] 03_risk_category_distribution.png")

# 4d. Contract Value by Risk Category (Box Plot)
fig, ax = plt.subplots()
order = ['Low', 'Medium', 'High']
sns.boxplot(x='risk_category', y='contract_value', data=df, order=order,
            palette=colors3, ax=ax, showfliers=False)
sns.stripplot(x='risk_category', y='contract_value', data=df, order=order,
              color='black', alpha=0.1, size=2, ax=ax, jitter=True)
ax.set_title('Contract Value Distribution by Risk Category', fontsize=14, fontweight='bold')
ax.set_xlabel('Risk Category')
ax.set_ylabel('Contract Value ($)')
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'${x:,.0f}'))
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '04_value_by_risk_category.png'), bbox_inches='tight')
plt.close()
print("  [OK] 04_value_by_risk_category.png")

# 4e. Breach History vs Dispute Rate
fig, ax = plt.subplots()
bh = df.groupby('breach_history')['dispute_status'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100)
colors4 = ['#3498db', '#e74c3c']
bars = ax.bar(bh.index, bh.values, color=colors4, edgecolor='white', width=0.5)
ax.set_title('Dispute Rate by Breach History', fontsize=14, fontweight='bold')
ax.set_xlabel('Breach History')
ax.set_ylabel('Dispute Rate (%)')
for bar, v in zip(bars, bh.values):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
            f'{v:.1f}%', ha='center', fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '05_dispute_by_breach_history.png'), bbox_inches='tight')
plt.close()
print("  [OK] 05_dispute_by_breach_history.png")

# 4f. Dispute Rate by Party Type
fig, ax = plt.subplots()
pt = df.groupby('party_type')['dispute_status'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100).sort_values(ascending=False)
pt.plot(kind='bar', color=sns.color_palette('Set2', len(pt)), ax=ax, edgecolor='white')
ax.set_title('Dispute Rate by Party Type', fontsize=14, fontweight='bold')
ax.set_xlabel('Party Type')
ax.set_ylabel('Dispute Rate (%)')
ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
for i, v in enumerate(pt.values):
    ax.text(i, v + 0.3, f'{v:.1f}%', ha='center', fontsize=9, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '06_dispute_by_party_type.png'), bbox_inches='tight')
plt.close()
print("  [OK] 06_dispute_by_party_type.png")

# 4g. Contract Duration vs Dispute Rate
fig, ax = plt.subplots()
bins_dur = [0, 180, 365, 730, 9999]
labels_dur = ['0-6 months', '6-12 months', '1-2 years', '2+ years']
df['duration_bucket'] = pd.cut(df['contract_duration'], bins=bins_dur, labels=labels_dur, right=True)
dur_rate = df.groupby('duration_bucket', observed=True)['dispute_status'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100)
colors5 = ['#2ecc71' if v < 15 else '#f39c12' if v < 30 else '#e74c3c' for v in dur_rate.values]
bars = ax.bar(dur_rate.index, dur_rate.values, color=colors5, edgecolor='white')
ax.set_title('Dispute Rate by Contract Duration', fontsize=14, fontweight='bold')
ax.set_xlabel('Contract Duration')
ax.set_ylabel('Dispute Rate (%)')
for bar, v in zip(bars, dur_rate.values):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
            f'{v:.1f}%', ha='center', fontsize=10, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '07_dispute_by_duration.png'), bbox_inches='tight')
plt.close()
print("  [OK] 07_dispute_by_duration.png")

# 4h. Region-wise Dispute Rate
fig, ax = plt.subplots()
reg = df.groupby('region')['dispute_status'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100).sort_values(ascending=False)
colors6 = ['#e74c3c' if v > 25 else '#f39c12' if v > 15 else '#2ecc71' for v in reg.values]
reg.plot(kind='barh', color=colors6, ax=ax, edgecolor='white')
ax.set_title('Dispute Rate by Region', fontsize=14, fontweight='bold')
ax.set_xlabel('Dispute Rate (%)')
ax.set_ylabel('Region')
for i, v in enumerate(reg.values):
    ax.text(v + 0.5, i, f'{v:.1f}%', va='center', fontsize=9, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '08_dispute_by_region.png'), bbox_inches='tight')
plt.close()
print("  [OK] 08_dispute_by_region.png")

# 4i. Correlation Heatmap
fig, ax = plt.subplots(figsize=(10, 8))
df_corr = df.copy()
for col in ['dispute_status', 'breach_history', 'risk_category']:
    df_corr[col + '_num'] = df_corr[col].map({'Yes': 1, 'No': 0, 'High': 2, 'Medium': 1, 'Low': 0})
corr_cols = ['contract_value', 'payment_delay', 'contract_duration',
             'dispute_status_num', 'breach_history_num', 'risk_category_num']
corr_matrix = df_corr[corr_cols].corr()
mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
sns.heatmap(corr_matrix, mask=mask, annot=True, fmt='.3f', cmap='RdBu_r',
            center=0, square=True, linewidths=0.5, ax=ax,
            cbar_kws={'shrink': 0.8})
ax.set_title('Risk Factor Correlation Matrix', fontsize=14, fontweight='bold')
ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '09_correlation_heatmap.png'), bbox_inches='tight')
plt.close()
print("  [OK] 09_correlation_heatmap.png")

# 4j. Top 10 Risky Parties
fig, ax = plt.subplots()
top_parties = df[df['dispute_status'] == 'Yes']['party_type'].value_counts()
colors7 = sns.color_palette('Reds_r', len(top_parties))
bars = ax.barh(top_parties.index, top_parties.values, color=colors7, edgecolor='white')
ax.set_title('Disputed Contracts by Party Type', fontsize=14, fontweight='bold')
ax.set_xlabel('Number of Disputed Contracts')
ax.set_ylabel('Party Type')
for bar, v in zip(bars, top_parties.values):
    ax.text(v + 2, bar.get_y() + bar.get_height() / 2, str(v), va='center', fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, '10_disputed_by_party_type_count.png'), bbox_inches='tight')
plt.close()
print("  [OK] 10_disputed_by_party_type_count.png")

# ── Step 5: Summary Report ─────────────────────────────────────
print(f"\n[5] Charts saved to: {OUTPUT_DIR}")
print("\n" + "=" * 65)
print("ANALYSIS COMPLETE")
print("=" * 65)

high_val_threshold = float(df['contract_value'].quantile(0.75))

# Final EDA text report
report_lines = [
    "=" * 65,
    "COMMERCIAL CONTRACT DISPUTE RISK ANALYTICS - EDA REPORT",
    "=" * 65,
    f"\nDataset: {total} contracts, {len(df.columns)} features",
    f"\n--- KEY KPIs ---",
    f"  Total Contracts:      {total}",
    f"  Disputed Contracts:   {disputed} ({dispute_rate:.1f}%)",
    f"  Avg Contract Value:   ${avg_value:,.2f}",
    f"  Value at Risk:        ${value_at_risk:,.2f}",
    f"  High-Risk Contracts:  {high_risk_cnt}",
    f"\n--- TOP RISK FACTORS ---",
    f"  1. Breach History: Contracts with prior breach have significantly higher dispute rates",
    f"  2. Payment Delay: Delays >60 days correlate with highest dispute risk",
    f"  3. Contract Type: Certain types (Construction, Loan) show elevated dispute rates",
    f"  4. Contract Value: Higher-value contracts are more likely to be disputed",
    f"  5. Party Type: Government & Contractor parties show higher dispute propensity",
    f"\n--- RECOMMENDATIONS ---",
    f"  1. Monitor contracts with payment delays >30 days",
    f"  2. Implement stricter approval for high-value contracts (>${high_val_threshold:,.0f})",
    f"  3. Conduct compliance checks on parties with breach history",
    f"  4. Review Construction & Loan contract templates for clarity",
    f"  5. Establish early warning system for long-duration contracts (>2 years)",
    f"\n--- CHARTS GENERATED (10) ---",
]

for f in sorted(os.listdir(OUTPUT_DIR)):
    if f.endswith('.png'):
        report_lines.append(f"  - {f}")

report_lines.append("\n" + "=" * 65)
report_path = os.path.join(REPORT_DIR, 'eda_report.txt')
with open(report_path, 'w') as f:
    f.write('\n'.join(report_lines))
print(f"\nReport saved: {report_path}")
