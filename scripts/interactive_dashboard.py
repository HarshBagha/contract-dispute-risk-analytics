"""
Interactive Contract Dispute Risk Dashboard (Plotly)
Run: python interactive_dashboard.py
Opens at http://127.0.0.1:8050
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
import os
import json

warnings.filterwarnings('ignore')

BASE = r'C:\Users\Harsh Bagha\OneDrive\Desktop\Work & Projects\New DataAnalystics Projects\Project 1\contract-dispute-risk-analytics'
DATA_PATH = os.path.join(BASE, 'data', 'processed', 'contract_disputes_clean.csv')
OUTPUT_DIR = os.path.join(BASE, 'outputs', 'interactive')
os.makedirs(OUTPUT_DIR, exist_ok=True)

df = pd.read_csv(DATA_PATH)

bins = [0, 1, 16, 31, 61, 999]
labels = ['No Delay', '1-15 days', '16-30 days', '31-60 days', '60+ days']
df['delay_bucket'] = pd.cut(df['payment_delay'], bins=bins, labels=labels, right=True)

bins_dur = [0, 180, 365, 730, 9999]
labels_dur = ['0-6 months', '6-12 months', '1-2 years', '2+ years']
df['duration_bucket'] = pd.cut(df['contract_duration'], bins=bins_dur, labels=labels_dur, right=True)

total = len(df)
disputed = (df['dispute_status'] == 'Yes').sum()
dispute_rate = round(disputed / total * 100, 1)
avg_value = round(df['contract_value'].mean(), 2)
value_at_risk = round(df[df['risk_category'] == 'High']['contract_value'].sum(), 2)
high_risk = (df['risk_category'] == 'High').sum()

theme = 'plotly_white'
color_map = {'High': '#e74c3c', 'Medium': '#f39c12', 'Low': '#2ecc71'}

# ── Chart 1: KPI Cards ────────────────────────────────────────
fig_kpi = make_subplots(
    rows=1, cols=6,
    specs=[[{'type': 'indicator'}]*6],
    subplot_titles=('Total Contracts', 'Dispute Rate', 'Avg Value',
                    'Value at Risk', 'High Risk', 'Disputed')
)
metrics = [
    (total, '$f', '', 1, 1), (dispute_rate, '.1f', '%', 1, 2),
    (avg_value, '$,.0f', '', 1, 3), (value_at_risk, '$,.0f', '', 1, 4),
    (high_risk, '', '', 1, 5), (disputed, '', '', 1, 6)
]
for val, fmt, suffix, r, c in metrics:
    fig_kpi.add_trace(go.Indicator(
        value=val, number={'valueformat': fmt, 'suffix': suffix},
        mode='number'), row=r, col=c)
fig_kpi.update_layout(height=250, template=theme, title_text='KPI Overview')
fig_kpi.write_html(os.path.join(OUTPUT_DIR, 'kpi_dashboard.html'))
print("[OK] kpi_dashboard.html")

# ── Chart 2: Dispute Rate by Contract Type ────────────────────
ct = df.groupby('contract_type')['dispute_status'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
ct.columns = ['contract_type', 'dispute_rate']
ct = ct.sort_values('dispute_rate', ascending=True)
fig1 = px.bar(ct, x='dispute_rate', y='contract_type', orientation='h',
              color='dispute_rate', color_continuous_scale='RdYlGn_r',
              title='Dispute Rate by Contract Type',
              labels={'dispute_rate': 'Dispute Rate (%)', 'contract_type': ''},
              text=ct['dispute_rate'].round(1).astype(str) + '%')
fig1.update_traces(textposition='outside', textfont_size=12)
fig1.update_layout(template=theme, height=500)
fig1.write_html(os.path.join(OUTPUT_DIR, 'chart_contract_type.html'))
print("[OK] chart_contract_type.html")

# ── Chart 3: Dispute Rate by Payment Delay ────────────────────
delay_grp = df.groupby('delay_bucket', observed=True)['dispute_status'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
delay_grp.columns = ['delay_bucket', 'dispute_rate']
fig2 = px.bar(delay_grp, x='delay_bucket', y='dispute_rate',
              color='dispute_rate', color_continuous_scale='RdYlGn_r',
              title='Dispute Rate by Payment Delay',
              labels={'delay_bucket': 'Payment Delay', 'dispute_rate': 'Dispute Rate (%)'},
              text=delay_grp['dispute_rate'].round(1).astype(str) + '%')
fig2.update_traces(textposition='outside')
fig2.update_layout(template=theme, height=450)
fig2.write_html(os.path.join(OUTPUT_DIR, 'chart_payment_delay.html'))
print("[OK] chart_payment_delay.html")

# ── Chart 4: Risk Category Distribution ────────────────────────
rc = df['risk_category'].value_counts().reset_index()
rc.columns = ['risk_category', 'count']
fig3 = px.pie(rc, values='count', names='risk_category',
              title='Risk Category Distribution',
              color='risk_category',
              color_discrete_map=color_map,
              hole=0.4)
fig3.update_traces(textposition='inside', textinfo='percent+label')
fig3.update_layout(template=theme, height=450)
fig3.write_html(os.path.join(OUTPUT_DIR, 'chart_risk_pie.html'))
print("[OK] chart_risk_pie.html")

# ── Chart 5: Contract Value by Risk Category ────────────────────
fig4 = px.box(df, x='risk_category', y='contract_value',
              color='risk_category', color_discrete_map=color_map,
              title='Contract Value Distribution by Risk Category',
              labels={'risk_category': 'Risk Category', 'contract_value': 'Contract Value ($)'},
              points='outliers',
              category_orders={'risk_category': ['Low', 'Medium', 'High']})
fig4.update_layout(template=theme, height=500,
                   yaxis_tickprefix='$', yaxis_tickformat=',')
fig4.write_html(os.path.join(OUTPUT_DIR, 'chart_value_box.html'))
print("[OK] chart_value_box.html")

# ── Chart 6: Breach History Impact ──────────────────────────────
bh = df.groupby('breach_history')['dispute_status'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
bh.columns = ['breach_history', 'dispute_rate']
fig5 = px.bar(bh, x='breach_history', y='dispute_rate',
              color='breach_history',
              color_discrete_map={'Yes': '#e74c3c', 'No': '#3498db'},
              title='Dispute Rate by Breach History',
              labels={'breach_history': 'Prior Breach', 'dispute_rate': 'Dispute Rate (%)'},
              text=bh['dispute_rate'].round(1).astype(str) + '%')
fig5.update_traces(textposition='outside', textfont_size=14)
fig5.update_layout(template=theme, height=400, showlegend=False)
fig5.write_html(os.path.join(OUTPUT_DIR, 'chart_breach_history.html'))
print("[OK] chart_breach_history.html")

# ── Chart 7: Scatter - Value vs Delay colored by Risk ──────────
fig6 = px.scatter(df.sample(min(2000, len(df)), random_state=42),
                  x='payment_delay', y='contract_value',
                  color='risk_category', color_discrete_map=color_map,
                  size='contract_duration', hover_data=['contract_type', 'party_type'],
                  title='Contract Value vs Payment Delay (by Risk)',
                  labels={'payment_delay': 'Payment Delay (days)',
                          'contract_value': 'Contract Value ($)'},
                  size_max=20, opacity=0.6)
fig6.update_layout(template=theme, height=550,
                   yaxis_tickprefix='$', yaxis_tickformat=',')
fig6.write_html(os.path.join(OUTPUT_DIR, 'chart_scatter.html'))
print("[OK] chart_scatter.html")

# ── Chart 8: Region Heatmap ────────────────────────────────────
region_ct = df.pivot_table(
    index='region', columns='risk_category', values='contract_id',
    aggfunc='count', fill_value=0)
fig7 = px.imshow(region_ct, text_auto=True, aspect='auto',
                 color_continuous_scale='Reds',
                 title='Regional Contract Risk Distribution',
                 labels={'x': 'Risk Category', 'y': 'Region', 'color': 'Count'})
fig7.update_layout(template=theme, height=450)
fig7.write_html(os.path.join(OUTPUT_DIR, 'chart_region_heatmap.html'))
print("[OK] chart_region_heatmap.html")

# ── Chart 9: Sunburst ──────────────────────────────────────────
df_sun = df.copy()
fig8 = px.sunburst(df_sun, path=['region', 'contract_type', 'risk_category'],
                   title='Contract Hierarchy: Region → Type → Risk',
                   color='risk_category', color_discrete_map=color_map)
fig8.update_layout(template=theme, height=600)
fig8.write_html(os.path.join(OUTPUT_DIR, 'chart_sunburst.html'))
print("[OK] chart_sunburst.html")

# ── Chart 10: Treemap ──────────────────────────────────────────
fig9 = px.treemap(df_sun, path=['risk_category', 'contract_type'],
                  values='contract_value', color='risk_category',
                  color_discrete_map=color_map,
                  title='Value at Risk Treemap',
                  hover_data={'contract_value': ':$,.0f'})
fig9.update_layout(template=theme, height=550)
fig9.write_html(os.path.join(OUTPUT_DIR, 'chart_treemap.html'))
print("[OK] chart_treemap.html")

# ── Summary: Create main dashboard page ────────────────────────
main_html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Contract Dispute Risk Analytics - Interactive Dashboard</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
        body {{ background: #f0f2f5; color: #333; }}
        .header {{ background: linear-gradient(135deg, #1a1a2e, #16213e); color: white; padding: 30px 50px; }}
        .header h1 {{ font-size: 28px; margin-bottom: 5px; }}
        .header p {{ color: #a0aec0; font-size: 14px; }}
        .kpi-row {{ display: flex; gap: 20px; padding: 25px 50px; flex-wrap: wrap; }}
        .kpi-card {{ background: white; border-radius: 12px; padding: 20px 25px; flex: 1; min-width: 150px;
                     box-shadow: 0 2px 8px rgba(0,0,0,0.08); text-align: center; }}
        .kpi-card .value {{ font-size: 28px; font-weight: 700; color: #1a1a2e; }}
        .kpi-card .label {{ font-size: 12px; color: #718096; text-transform: uppercase; letter-spacing: 1px; margin-top: 5px; }}
        .charts-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(500px, 1fr)); gap: 25px; padding: 0 50px 50px; }}
        .chart-card {{ background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
        .chart-card iframe {{ width: 100%; height: 480px; border: none; }}
        .footer {{ text-align: center; padding: 30px; color: #718096; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 Commercial Contract Dispute Risk Analytics</h1>
        <p>Interactive dashboard built with Python &amp; Plotly • {total:,} contracts analyzed • {dispute_rate}% dispute rate</p>
    </div>

    <div class="kpi-row">
        <div class="kpi-card"><div class="value">{total:,}</div><div class="label">Total Contracts</div></div>
        <div class="kpi-card"><div class="value">{dispute_rate}%</div><div class="label">Dispute Rate</div></div>
        <div class="kpi-card"><div class="value">${avg_value:,.0f}</div><div class="label">Avg Value</div></div>
        <div class="kpi-card"><div class="value">${value_at_risk:,.0f}</div><div class="label">Value at Risk</div></div>
        <div class="kpi-card"><div class="value">{high_risk:,}</div><div class="label">High Risk</div></div>
    </div>

    <div class="charts-grid">
        <div class="chart-card"><iframe src="chart_contract_type.html"></iframe></div>
        <div class="chart-card"><iframe src="chart_payment_delay.html"></iframe></div>
        <div class="chart-card"><iframe src="chart_risk_pie.html"></iframe></div>
        <div class="chart-card"><iframe src="chart_value_box.html"></iframe></div>
        <div class="chart-card"><iframe src="chart_breach_history.html"></iframe></div>
        <div class="chart-card"><iframe src="chart_scatter.html"></iframe></div>
        <div class="chart-card"><iframe src="chart_region_heatmap.html"></iframe></div>
        <div class="chart-card"><iframe src="chart_sunburst.html"></iframe></div>
        <div class="chart-card"><iframe src="chart_treemap.html"></iframe></div>
        <div class="chart-card"><iframe src="kpi_dashboard.html" style="height:300px;"></iframe></div>
    </div>

    <div class="footer">
        <p>Built with Python, Plotly &amp; Pandas • Commercial Contract Dispute Risk Analytics Project</p>
    </div>
</body>
</html>'''

main_path = os.path.join(OUTPUT_DIR, 'index.html')
with open(main_path, 'w', encoding='utf-8') as f:
    f.write(main_html)
print(f"[OK] index.html — Open this file in a browser to view the full dashboard")
print(f"\nAll interactive charts saved to: {OUTPUT_DIR}")
print(f"Open: {main_path}")
