import pandas as pd
import numpy as np
import plotly
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os, json, base64, warnings
warnings.filterwarnings('ignore')

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
df = pd.read_csv(os.path.join(BASE, 'data', 'processed', 'contract_disputes_clean.csv'))

bins = [0, 1, 16, 31, 61, 999]
labels = ['No Delay', '1-15 days', '16-30 days', '31-60 days', '60+ days']
df['delay_bucket'] = pd.cut(df['payment_delay'], bins=bins, labels=labels, right=True)
bins_dur = [0, 180, 365, 730, 9999]
labels_dur = ['0-6 months', '6-12 months', '1-2 years', '2+ years']
df['duration_bucket'] = pd.cut(df['contract_duration'], bins=bins_dur, labels=labels_dur, right=True)

total = len(df)
disputed = int((df['dispute_status'] == 'Yes').sum())
dispute_rate = round(disputed / total * 100, 1)
avg_value = round(df['contract_value'].mean(), 2)
value_at_risk = round(df[df['risk_category'] == 'High']['contract_value'].sum(), 2)
high_risk = int((df['risk_category'] == 'High').sum())
total_value = round(df['contract_value'].sum(), 2)
color_map = {'High': '#e74c3c', 'Medium': '#f39c12', 'Low': '#2ecc71'}
theme = 'plotly_white'

figures = {}

ct = df.groupby('contract_type')['dispute_status'].apply(lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
ct.columns = ['contract_type', 'dispute_rate']
ct = ct.sort_values('dispute_rate', ascending=True)
figures['ct'] = px.bar(ct, x='dispute_rate', y='contract_type', orientation='h',
    color='dispute_rate', color_continuous_scale='RdYlGn_r',
    text=ct['dispute_rate'].round(1).astype(str) + '%', height=380)
figures['ct'].update_traces(textposition='outside', textfont_size=11)
figures['ct'].update_layout(margin=dict(l=10, r=50, t=10, b=10), template=theme,
    xaxis_title='Dispute Rate (%)', yaxis_title='', showlegend=False, coloraxis_showscale=False)

delay_grp = df.groupby('delay_bucket', observed=True)['dispute_status'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
delay_grp.columns = ['delay_bucket', 'dispute_rate']
figures['delay'] = px.bar(delay_grp, x='delay_bucket', y='dispute_rate',
    color='dispute_rate', color_continuous_scale='RdYlGn_r',
    text=delay_grp['dispute_rate'].round(1).astype(str) + '%', height=300)
figures['delay'].update_traces(textposition='outside', textfont_size=12)
figures['delay'].update_layout(margin=dict(t=10, b=10, l=10, r=10), template=theme,
    xaxis_title='', yaxis_title='Dispute Rate (%)', showlegend=False, coloraxis_showscale=False)

rc = df['risk_category'].value_counts().reset_index()
rc.columns = ['risk_category', 'count']
figures['pie'] = px.pie(rc, values='count', names='risk_category',
    color='risk_category', color_discrete_map=color_map, hole=0.45, height=380)
figures['pie'].update_traces(textposition='inside', textinfo='percent+label', textfont_size=13)
figures['pie'].update_layout(margin=dict(t=10, b=10, l=10, r=10), template=theme, showlegend=False)

bh = df.groupby('breach_history')['dispute_status'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
bh.columns = ['breach_history', 'dispute_rate']
figures['bh'] = px.bar(bh, x='breach_history', y='dispute_rate',
    color='breach_history', color_discrete_map={'Yes': '#e74c3c', 'No': '#3498db'},
    text=bh['dispute_rate'].round(1).astype(str) + '%', height=300)
figures['bh'].update_traces(textposition='outside', textfont_size=14)
figures['bh'].update_layout(margin=dict(t=10, b=10, l=10, r=10), template=theme,
    xaxis_title='Prior Breach', yaxis_title='Dispute Rate (%)', showlegend=False)

pt = df.groupby('party_type')['dispute_status'].apply(lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
pt.columns = ['party_type', 'dispute_rate']
pt = pt.sort_values('dispute_rate', ascending=True)
figures['pt'] = px.bar(pt, x='dispute_rate', y='party_type', orientation='h',
    color='dispute_rate', color_continuous_scale='RdYlGn_r',
    text=pt['dispute_rate'].round(1).astype(str) + '%', height=350)
figures['pt'].update_traces(textposition='outside', textfont_size=11)
figures['pt'].update_layout(margin=dict(t=10, b=10, l=10, r=50), template=theme,
    xaxis_title='Dispute Rate (%)', yaxis_title='', showlegend=False, coloraxis_showscale=False)

reg = df.groupby('region')['dispute_status'].apply(lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
reg.columns = ['region', 'dispute_rate']
reg = reg.sort_values('dispute_rate', ascending=True)
figures['reg'] = px.bar(reg, x='dispute_rate', y='region', orientation='h',
    color='dispute_rate', color_continuous_scale='RdYlGn_r',
    text=reg['dispute_rate'].round(1).astype(str) + '%', height=350)
figures['reg'].update_traces(textposition='outside', textfont_size=11)
figures['reg'].update_layout(margin=dict(t=10, b=10, l=10, r=50), template=theme,
    xaxis_title='Dispute Rate (%)', yaxis_title='', showlegend=False, coloraxis_showscale=False)

dur = df.groupby('duration_bucket', observed=True)['dispute_status'].apply(
    lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
dur.columns = ['duration_bucket', 'dispute_rate']
figures['dur'] = px.bar(dur, x='duration_bucket', y='dispute_rate',
    color='dispute_rate', color_continuous_scale='RdYlGn_r',
    text=dur['dispute_rate'].round(1).astype(str) + '%', height=300)
figures['dur'].update_traces(textposition='outside', textfont_size=12)
figures['dur'].update_layout(margin=dict(t=10, b=10, l=10, r=10), template=theme,
    xaxis_title='', yaxis_title='Dispute Rate (%)', showlegend=False, coloraxis_showscale=False)

figures['box'] = px.box(df, x='risk_category', y='contract_value',
    color='risk_category', color_discrete_map=color_map,
    category_orders={'risk_category': ['Low', 'Medium', 'High']},
    points='outliers', height=400)
figures['box'].update_layout(margin=dict(t=10, b=10, l=10, r=10), template=theme,
    xaxis_title='Risk Category', yaxis_title='Contract Value ($)',
    showlegend=False, yaxis_tickprefix='$', yaxis_tickformat=',')

figures['tree'] = px.treemap(df, path=['risk_category', 'contract_type'],
    values='contract_value', color='risk_category',
    color_discrete_map=color_map, height=400,
    hover_data={'contract_value': ':$,.0f'})
figures['tree'].update_traces(textinfo='label+value', textfont_size=12)
figures['tree'].update_layout(margin=dict(t=10, b=10, l=10, r=10), template=theme)

sample = df.sample(min(1500, len(df)), random_state=42) if len(df) > 1500 else df
figures['scatter'] = px.scatter(sample, x='payment_delay', y='contract_value',
    color='risk_category', color_discrete_map=color_map,
    size='contract_duration', hover_data=['contract_type', 'party_type'],
    size_max=15, opacity=0.55, height=400)
figures['scatter'].update_layout(margin=dict(t=10, b=10, l=10, r=10), template=theme,
    xaxis_title='Payment Delay (days)', yaxis_title='Contract Value ($)',
    yaxis_tickprefix='$', yaxis_tickformat=',')

figures['sun'] = px.sunburst(df, path=['region', 'contract_type', 'risk_category'],
    color='risk_category', color_discrete_map=color_map, height=400)
figures['sun'].update_layout(margin=dict(t=10, b=10, l=10, r=10), template=theme)

corr_df = df.copy()
for col in ['dispute_status', 'breach_history', 'risk_category']:
    corr_df[col + '_num'] = corr_df[col].map({'Yes': 1, 'No': 0, 'High': 2, 'Medium': 1, 'Low': 0})
corr_cols = [c for c in ['contract_value', 'payment_delay', 'contract_duration',
    'dispute_status_num', 'breach_history_num', 'risk_category_num'] if c in corr_df.columns]
corr_matrix = corr_df[corr_cols].corr()
figures['heat'] = px.imshow(corr_matrix, text_auto='.3f', aspect='auto',
    color_continuous_scale='RdBu_r', height=300, zmin=-1, zmax=1)
figures['heat'].update_layout(margin=dict(t=10, b=10, l=10, r=10), template=theme)

chart_json = {}
for k, fig in figures.items():
    chart_json[k] = json.dumps(fig.to_dict(), cls=plotly.utils.PlotlyJSONEncoder)

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Contract Dispute Risk Analytics</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; font-family:'Segoe UI',Tahoma,Geneva,Verdana,sans-serif; }}
body {{ background:#f0f2f5; color:#333; }}
.header {{ background:linear-gradient(135deg,#1a1a2e,#16213e); color:white; padding:30px 40px; }}
.header h1 {{ font-size:26px; margin-bottom:4px; }}
.header p {{ color:#a0aec0; font-size:13px; }}
.kpi-row {{ display:flex; gap:16px; padding:20px 40px; flex-wrap:wrap; }}
.kpi-card {{ background:white; border-radius:12px; padding:18px 22px; flex:1; min-width:130px; box-shadow:0 2px 8px rgba(0,0,0,0.08); }}
.kpi-card .value {{ font-size:26px; font-weight:700; color:#1a1a2e; }}
.kpi-card .label {{ font-size:11px; color:#718096; text-transform:uppercase; letter-spacing:1px; margin-top:4px; }}
.charts-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(480px,1fr)); gap:20px; padding:0 40px 40px; }}
.chart-card {{ background:white; border-radius:12px; padding:16px; box-shadow:0 2px 8px rgba(0,0,0,0.08); }}
.chart-card h3 {{ font-size:14px; font-weight:600; color:#1a1a2e; margin:0 0 8px 0; padding-bottom:8px; border-bottom:1px solid #f0f2f5; }}
.chart-card .plot {{ width:100%; height:380px; }}
.footer {{ text-align:center; padding:24px; color:#718096; font-size:12px; }}
</style>
</head>
<body>
<div class="header">
<h1>&#x2696;&#xFE0F; Commercial Contract Dispute Risk Analytics</h1>
<p>{total:,} contracts &bull; {dispute_rate}% dispute rate &bull; {df['contract_type'].nunique()} contract types &bull; {df['region'].nunique()} regions</p>
</div>
<div class="kpi-row">
<div class="kpi-card"><div class="value">{total:,}</div><div class="label">Total Contracts</div></div>
<div class="kpi-card"><div class="value">{dispute_rate}%</div><div class="label">Dispute Rate</div></div>
<div class="kpi-card"><div class="value">${avg_value:,.0f}</div><div class="label">Avg Value</div></div>
<div class="kpi-card"><div class="value">${value_at_risk:,.0f}</div><div class="label">Value at Risk</div></div>
<div class="kpi-card"><div class="value">{high_risk:,}</div><div class="label">High Risk</div></div>
<div class="kpi-card"><div class="value">${total_value:,.0f}</div><div class="label">Total Value</div></div>
</div>
<div class="charts-grid">
<div class="chart-card"><h3>Dispute Rate by Contract Type</h3><div id="ct" class="plot"></div></div>
<div class="chart-card"><h3>Dispute Rate by Payment Delay</h3><div id="delay" class="plot"></div></div>
<div class="chart-card"><h3>Risk Category Distribution</h3><div id="pie" class="plot"></div></div>
<div class="chart-card"><h3>Dispute Rate by Breach History</h3><div id="bh" class="plot"></div></div>
<div class="chart-card"><h3>Dispute Rate by Party Type</h3><div id="pt" class="plot"></div></div>
<div class="chart-card"><h3>Dispute Rate by Region</h3><div id="reg" class="plot"></div></div>
<div class="chart-card"><h3>Dispute Rate by Contract Duration</h3><div id="dur" class="plot"></div></div>
<div class="chart-card"><h3>Contract Value by Risk Category</h3><div id="box" class="plot"></div></div>
<div class="chart-card"><h3>Value at Risk Treemap</h3><div id="tree" class="plot"></div></div>
<div class="chart-card"><h3>Value vs Payment Delay</h3><div id="scatter" class="plot"></div></div>
<div class="chart-card"><h3>Region &rarr; Type &rarr; Risk</h3><div id="sun" class="plot"></div></div>
<div class="chart-card"><h3>Risk Factor Correlation</h3><div id="heat" class="plot" style="height:320px;"></div></div>
</div>
<div class="footer">
Built with Python, Plotly &amp; Pandas &bull; Commercial Contract Dispute Risk Analytics
</div>
<script>
var charts = {json.dumps(chart_json)};
for(var key in charts){{ Plotly.newPlot(key, JSON.parse(charts[key]).data, JSON.parse(charts[key]).layout, {{responsive:true}}); }}
</script>
</body>
</html>'''

out = os.path.join(BASE, 'outputs', 'interactive', 'full_dashboard.html')
with open(out, 'w', encoding='utf-8') as f:
    f.write(html)
print(f"[OK] Created single-file dashboard: {out}")
print(f"File size: {os.path.getsize(out) / 1024:.0f} KB")
