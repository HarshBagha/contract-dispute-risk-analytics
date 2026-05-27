import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from datetime import datetime
import os
import base64
from io import BytesIO, StringIO

st.set_page_config(
    page_title="Contract Dispute Risk Analytics",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ─────────────────────────────────────────────────
st.markdown("""
<style>
    /* Global */
    .stApp { background: #f0f2f5; }
    .block-container { padding: 1.5rem 2rem; max-width: 100%; }

    /* Header */
    .main-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 1.8rem 2.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 1.8rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    }
    .main-header h1 { font-size: 2rem; font-weight: 700; margin: 0; letter-spacing: -0.5px; }
    .main-header p { font-size: 0.9rem; color: #a0aec0; margin: 6px 0 0 0; }

    /* KPI Cards */
    .kpi-card {
        background: white;
        border-radius: 14px;
        padding: 1.2rem 1.5rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        border-left: 4px solid #1a1a2e;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .kpi-card:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(0,0,0,0.1); }
    .kpi-card .label { font-size: 0.75rem; color: #718096; text-transform: uppercase; letter-spacing: 1px; font-weight: 600; }
    .kpi-card .value { font-size: 1.8rem; font-weight: 700; color: #1a1a2e; line-height: 1.2; margin-top: 4px; }
    .kpi-card .sub { font-size: 0.8rem; color: #a0aec0; margin-top: 2px; }

    /* Sidebar */
    section[data-testid="stSidebar"] > div:first-child {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
        padding: 1.5rem 1rem;
    }
    section[data-testid="stSidebar"] .stMarkdown { color: #e2e8f0; }
    section[data-testid="stSidebar"] label { color: #a0aec0 !important; font-size: 0.75rem !important; font-weight: 600 !important; text-transform: uppercase; letter-spacing: 0.5px; }
    section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p { font-size: 0.75rem !important; color: #a0aec0 !important; }
    .sidebar-header { color: white; font-size: 1.2rem; font-weight: 700; margin-bottom: 1.5rem; display: flex; align-items: center; gap: 10px; }
    .sidebar-header span { font-size: 1.5rem; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { gap: 8px; background: white; padding: 6px 10px; border-radius: 12px; box-shadow: 0 1px 4px rgba(0,0,0,0.05); }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px !important; padding: 8px 18px !important; font-weight: 600;
        font-size: 0.85rem; transition: all 0.2s;
    }
    .stTabs [aria-selected="true"] { background: #1a1a2e !important; color: white !important; }

    /* Cards for charts */
    .chart-card {
        background: white;
        border-radius: 14px;
        padding: 1rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        margin-bottom: 1.2rem;
    }
    .chart-card h3 { font-size: 0.95rem; font-weight: 600; color: #1a1a2e; margin: 0 0 0.5rem 0; padding-bottom: 0.5rem; border-bottom: 1px solid #f0f2f5; }

    /* Download button */
    .download-btn { display: inline-flex; align-items: center; gap: 6px; }

    /* Data table */
    .dataframe { font-size: 0.8rem; }
    .dataframe thead th { background: #1a1a2e !important; color: white !important; }

    /* Recommendations */
    .rec-card {
        background: white; border-radius: 12px; padding: 1.2rem 1.5rem;
        border-left: 4px solid; margin-bottom: 0.8rem; box-shadow: 0 1px 6px rgba(0,0,0,0.04);
    }
    .rec-high { border-color: #e74c3c; }
    .rec-med { border-color: #f39c12; }
    .rec-low { border-color: #2ecc71; }
    .rec-card h4 { margin: 0 0 4px 0; font-size: 0.9rem; }
    .rec-card p { margin: 0; font-size: 0.8rem; color: #718096; }

    /* Divider */
    .custom-divider { height: 2px; background: linear-gradient(90deg, #1a1a2e, transparent); margin: 0.5rem 0 1rem 0; border-radius: 2px; }

    /* Upload area */
    .uploadedFile { border: 2px dashed #cbd5e0; border-radius: 12px; padding: 2rem; text-align: center; }
</style>
""", unsafe_allow_html=True)

# ── Constants & Helpers ────────────────────────────────────────
COLOR_MAP = {'High': '#e74c3c', 'Medium': '#f39c12', 'Low': '#2ecc71'}
DELAY_BINS = [0, 1, 16, 31, 61, 999]
DELAY_LABELS = ['No Delay', '1-15 days', '16-30 days', '31-60 days', '60+ days']
DUR_BINS = [0, 180, 365, 730, 9999]
DUR_LABELS = ['0-6 months', '6-12 months', '1-2 years', '2+ years']

def add_delay_bucket(df):
    df['delay_bucket'] = pd.cut(df['payment_delay'], bins=DELAY_BINS, labels=DELAY_LABELS, right=True)
    return df

def add_duration_bucket(df):
    df['duration_bucket'] = pd.cut(df['contract_duration'], bins=DUR_BINS, labels=DUR_LABELS, right=True)
    return df

def style_value(v):
    if v >= 1_000_000:
        return f"${v/1_000_000:.2f}M"
    if v >= 1_000:
        return f"${v/1_000:.1f}K"
    return f"${v:.0f}"

def fmt_pct(v):
    return f"{v:.1f}%"

@st.cache_data
def compute_kpis(df):
    total = len(df)
    disputed = (df['dispute_status'] == 'Yes').sum()
    dispute_rate = disputed / total * 100 if total else 0
    avg_value = df['contract_value'].mean() if total else 0
    value_at_risk = df[df['risk_category'] == 'High']['contract_value'].sum()
    high_risk = (df['risk_category'] == 'High').sum()
    total_value = df['contract_value'].sum()
    return {
        'total': total, 'disputed': disputed, 'dispute_rate': dispute_rate,
        'avg_value': avg_value, 'value_at_risk': value_at_risk,
        'high_risk': high_risk, 'total_value': total_value
    }

def get_data_description(df):
    desc = []
    if not df.empty:
        desc.append(f"{len(df):,} contracts")
        desc.append(f"{df['contract_type'].nunique()} contract types")
        desc.append(f"{df['region'].nunique()} regions")
        desc.append(f"{df['party_type'].nunique()} party types")
    return " • ".join(desc)

# ── Session State ──────────────────────────────────────────────
if 'df' not in st.session_state:
    default_path = r'C:\Users\Harsh Bagha\OneDrive\Desktop\Work & Projects\New DataAnalystics Projects\Project 1\contract-dispute-risk-analytics\data\processed\contract_disputes_clean.csv'
    try:
        st.session_state.df = pd.read_csv(default_path)
        st.session_state.source = "Default Dataset"
    except:
        st.session_state.df = pd.DataFrame()
        st.session_state.source = "No Data"

# ── SIDEBAR ─────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-header"><span>⚖️</span> Risk Analytics</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Upload CSV", type=['csv'],
        help="Upload your own contract dispute data CSV"
    )

    if uploaded_file:
        try:
            new_df = pd.read_csv(uploaded_file)
            st.session_state.df = new_df
            st.session_state.source = uploaded_file.name
            st.success(f"✅ Loaded {uploaded_file.name}")
        except Exception as e:
            st.error(f"Error loading file: {e}")

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    df = st.session_state.df.copy()
    if not df.empty:
        st.markdown(f"**Current Data:** {st.session_state.source}")
        st.caption(get_data_description(df))

        # Ensure bucket columns exist for filtering
        if 'payment_delay' in df.columns and 'delay_bucket' not in df.columns:
            df = add_delay_bucket(df)
        if 'contract_duration' in df.columns and 'duration_bucket' not in df.columns:
            df = add_duration_bucket(df)

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
        st.markdown("### Filters")

        contract_types = ['All'] + sorted(df['contract_type'].dropna().unique().tolist()) if 'contract_type' in df.columns else ['All']
        selected_types = st.multiselect("Contract Type", contract_types, default=['All'])

        regions = ['All'] + sorted(df['region'].dropna().unique().tolist()) if 'region' in df.columns else ['All']
        selected_regions = st.multiselect("Region", regions, default=['All'])

        risk_cats = ['All'] + sorted(df['risk_category'].dropna().unique().tolist()) if 'risk_category' in df.columns else ['All']
        selected_risk = st.multiselect("Risk Category", risk_cats, default=['All'])

        party_types = ['All'] + sorted(df['party_type'].dropna().unique().tolist()) if 'party_type' in df.columns else ['All']
        selected_parties = st.multiselect("Party Type", party_types, default=['All'])

        value_range = None
        if 'contract_value' in df.columns:
            min_val, max_val = float(df['contract_value'].min()), float(df['contract_value'].max())
            value_range = st.slider(
                "Contract Value Range",
                min_value=min_val, max_value=max_val,
                value=(min_val, max_val),
                format="$%.0f"
            )

        delay_range = None
        if 'payment_delay' in df.columns:
            min_d, max_d = int(df['payment_delay'].min()), int(df['payment_delay'].max())
            delay_range = st.slider("Payment Delay (days)", min_d, max_d, (min_d, max_d))

        # Apply filters
        mask = pd.Series(True, index=df.index)
        if 'All' not in selected_types and selected_types:
            mask &= df['contract_type'].isin(selected_types)
        if 'All' not in selected_regions and selected_regions:
            mask &= df['region'].isin(selected_regions)
        if 'All' not in selected_risk and selected_risk:
            mask &= df['risk_category'].isin(selected_risk)
        if 'All' not in selected_parties and selected_parties:
            mask &= df['party_type'].isin(selected_parties)
        if value_range and 'contract_value' in df.columns:
            mask &= (df['contract_value'] >= value_range[0]) & (df['contract_value'] <= value_range[1])
        if delay_range and 'payment_delay' in df.columns:
            mask &= (df['payment_delay'] >= delay_range[0]) & (df['payment_delay'] <= delay_range[1])

        filtered_df = df[mask].copy()
    else:
        filtered_df = df.copy()

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
    st.markdown("### Actions")
    if not filtered_df.empty:
        csv = filtered_df.to_csv(index=False)
        b64 = base64.b64encode(csv.encode()).decode()
        href = f'<a href="data:file/csv;base64,{b64}" download="filtered_contracts.csv" style="display:block;text-align:center;padding:10px 16px;background:#2ecc71;color:white;border-radius:8px;text-decoration:none;font-weight:600;font-size:0.85rem;">⬇ Download Filtered Data</a>'
        st.markdown(href, unsafe_allow_html=True)

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
    st.caption("Built with Streamlit • v1.0")

# ── MAIN CONTENT ───────────────────────────────────────────────
st.markdown(f"""
<div class="main-header">
    <h1>⚖️ Commercial Contract Dispute Risk Analytics</h1>
    <p>{get_data_description(filtered_df)} • {st.session_state.source}</p>
</div>
""", unsafe_allow_html=True)

if filtered_df.empty:
    st.warning("No data matches the selected filters. Try adjusting your filter criteria.")
    st.stop()

kpis = compute_kpis(filtered_df)

# ── KPI ROW ─────────────────────────────────────────────────────
col1, col2, col3, col4, col5, col6 = st.columns(6)
with col1:
    st.markdown(f"""
    <div class="kpi-card" style="border-left-color:#3498db;">
        <div class="label">Total Contracts</div>
        <div class="value">{kpis['total']:,}</div>
        <div class="sub">in scope</div>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <div class="kpi-card" style="border-left-color:#e74c3c;">
        <div class="label">Dispute Rate</div>
        <div class="value">{fmt_pct(kpis['dispute_rate'])}</div>
        <div class="sub">{kpis['disputed']:,} disputed</div>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown(f"""
    <div class="kpi-card" style="border-left-color:#9b59b6;">
        <div class="label">Avg Value</div>
        <div class="value">{style_value(kpis['avg_value'])}</div>
        <div class="sub">per contract</div>
    </div>
    """, unsafe_allow_html=True)
with col4:
    st.markdown(f"""
    <div class="kpi-card" style="border-left-color:#e67e22;">
        <div class="label">Value at Risk</div>
        <div class="value">{style_value(kpis['value_at_risk'])}</div>
        <div class="sub">high-risk total</div>
    </div>
    """, unsafe_allow_html=True)
with col5:
    st.markdown(f"""
    <div class="kpi-card" style="border-left-color:#e74c3c;">
        <div class="label">High Risk</div>
        <div class="value">{kpis['high_risk']:,}</div>
        <div class="sub">contracts</div>
    </div>
    """, unsafe_allow_html=True)
with col6:
    st.markdown(f"""
    <div class="kpi-card" style="border-left-color:#2ecc71;">
        <div class="label">Total Value</div>
        <div class="value">{style_value(kpis['total_value'])}</div>
        <div class="sub">portfolio total</div>
    </div>
    """, unsafe_allow_html=True)

# ── TABS ────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Overview", "🔍 Risk Analysis", "📈 Financial Impact", "📋 Data Explorer", "💡 Recommendations"])

# ── TAB 1: Overview ────────────────────────────────────────────
with tab1:
    r1c1, r1c2 = st.columns([0.6, 0.4])
    with r1c1:
        st.markdown('<div class="chart-card"><h3>Dispute Rate by Contract Type</h3>', unsafe_allow_html=True)
        ct = filtered_df.groupby('contract_type')['dispute_status'].apply(
            lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
        ct.columns = ['contract_type', 'dispute_rate']
        ct = ct.sort_values('dispute_rate', ascending=True)
        fig_ct = px.bar(ct, x='dispute_rate', y='contract_type', orientation='h',
                        color='dispute_rate', color_continuous_scale='RdYlGn_r',
                        text=ct['dispute_rate'].round(1).astype(str) + '%',
                        height=380)
        fig_ct.update_traces(textposition='outside', textfont_size=11)
        fig_ct.update_layout(margin=dict(l=10, r=50, t=10, b=10), template='plotly_white',
                             xaxis_title='Dispute Rate (%)', yaxis_title='', showlegend=False,
                             coloraxis_showscale=False)
        st.plotly_chart(fig_ct, width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with r1c2:
        st.markdown('<div class="chart-card"><h3>Risk Category Distribution</h3>', unsafe_allow_html=True)
        rc = filtered_df['risk_category'].value_counts().reset_index()
        rc.columns = ['risk_category', 'count']
        fig_pie = px.pie(rc, values='count', names='risk_category',
                         color='risk_category', color_discrete_map=COLOR_MAP,
                         hole=0.45, height=380)
        fig_pie.update_traces(textposition='inside', textinfo='percent+label', textfont_size=13)
        fig_pie.update_layout(margin=dict(t=10, b=10, l=10, r=10), template='plotly_white', showlegend=False)
        st.plotly_chart(fig_pie, width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    r2c1, r2c2 = st.columns(2)
    with r2c1:
        st.markdown('<div class="chart-card"><h3>Dispute Rate by Payment Delay</h3>', unsafe_allow_html=True)
        filtered_df = add_delay_bucket(filtered_df)
        delay_g = filtered_df.groupby('delay_bucket', observed=True)['dispute_status'].apply(
            lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
        delay_g.columns = ['delay_bucket', 'dispute_rate']
        fig_delay = px.bar(delay_g, x='delay_bucket', y='dispute_rate',
                           color='dispute_rate', color_continuous_scale='RdYlGn_r',
                           text=delay_g['dispute_rate'].round(1).astype(str) + '%',
                           height=300)
        fig_delay.update_traces(textposition='outside', textfont_size=12)
        fig_delay.update_layout(margin=dict(t=10, b=10, l=10, r=10), template='plotly_white',
                                xaxis_title='', yaxis_title='Dispute Rate (%)', showlegend=False,
                                coloraxis_showscale=False)
        st.plotly_chart(fig_delay, width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with r2c2:
        st.markdown('<div class="chart-card"><h3>Dispute Rate by Breach History</h3>', unsafe_allow_html=True)
        bh = filtered_df.groupby('breach_history')['dispute_status'].apply(
            lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
        bh.columns = ['breach_history', 'dispute_rate']
        fig_bh = px.bar(bh, x='breach_history', y='dispute_rate',
                        color='breach_history',
                        color_discrete_map={'Yes': '#e74c3c', 'No': '#3498db'},
                        text=bh['dispute_rate'].round(1).astype(str) + '%',
                        height=300)
        fig_bh.update_traces(textposition='outside', textfont_size=14)
        fig_bh.update_layout(margin=dict(t=10, b=10, l=10, r=10), template='plotly_white',
                             xaxis_title='Prior Breach', yaxis_title='Dispute Rate (%)',
                             showlegend=False)
        st.plotly_chart(fig_bh, width=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ── TAB 2: Risk Analysis ───────────────────────────────────────
with tab2:
    r1c1, r1c2 = st.columns(2)
    with r1c1:
        st.markdown('<div class="chart-card"><h3>Dispute Rate by Party Type</h3>', unsafe_allow_html=True)
        pt = filtered_df.groupby('party_type')['dispute_status'].apply(
            lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
        pt.columns = ['party_type', 'dispute_rate']
        pt = pt.sort_values('dispute_rate', ascending=True)
        fig_pt = px.bar(pt, x='dispute_rate', y='party_type', orientation='h',
                        color='dispute_rate', color_continuous_scale='RdYlGn_r',
                        text=pt['dispute_rate'].round(1).astype(str) + '%',
                        height=350)
        fig_pt.update_traces(textposition='outside', textfont_size=11)
        fig_pt.update_layout(margin=dict(t=10, b=10, l=10, r=50), template='plotly_white',
                             xaxis_title='Dispute Rate (%)', yaxis_title='', showlegend=False,
                             coloraxis_showscale=False)
        st.plotly_chart(fig_pt, width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with r1c2:
        st.markdown('<div class="chart-card"><h3>Dispute Rate by Region</h3>', unsafe_allow_html=True)
        reg = filtered_df.groupby('region')['dispute_status'].apply(
            lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
        reg.columns = ['region', 'dispute_rate']
        reg = reg.sort_values('dispute_rate', ascending=True)
        fig_reg = px.bar(reg, x='dispute_rate', y='region', orientation='h',
                         color='dispute_rate', color_continuous_scale='RdYlGn_r',
                         text=reg['dispute_rate'].round(1).astype(str) + '%',
                         height=350)
        fig_reg.update_traces(textposition='outside', textfont_size=11)
        fig_reg.update_layout(margin=dict(t=10, b=10, l=10, r=50), template='plotly_white',
                              xaxis_title='Dispute Rate (%)', yaxis_title='', showlegend=False,
                              coloraxis_showscale=False)
        st.plotly_chart(fig_reg, width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    r2c1, r2c2 = st.columns(2)
    with r2c1:
        st.markdown('<div class="chart-card"><h3>Dispute Rate by Contract Duration</h3>', unsafe_allow_html=True)
        filtered_df = add_duration_bucket(filtered_df)
        dur = filtered_df.groupby('duration_bucket', observed=True)['dispute_status'].apply(
            lambda x: (x == 'Yes').sum() / len(x) * 100).reset_index()
        dur.columns = ['duration_bucket', 'dispute_rate']
        fig_dur = px.bar(dur, x='duration_bucket', y='dispute_rate',
                         color='dispute_rate', color_continuous_scale='RdYlGn_r',
                         text=dur['dispute_rate'].round(1).astype(str) + '%',
                         height=300)
        fig_dur.update_traces(textposition='outside', textfont_size=12)
        fig_dur.update_layout(margin=dict(t=10, b=10, l=10, r=10), template='plotly_white',
                              xaxis_title='', yaxis_title='Dispute Rate (%)', showlegend=False,
                              coloraxis_showscale=False)
        st.plotly_chart(fig_dur, width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with r2c2:
        st.markdown('<div class="chart-card"><h3>Risk Factor Correlation</h3>', unsafe_allow_html=True)
        corr_df = filtered_df.copy()
        for col in ['dispute_status', 'breach_history', 'risk_category']:
            if col in corr_df.columns:
                corr_df[col + '_num'] = corr_df[col].map({'Yes': 1, 'No': 0, 'High': 2, 'Medium': 1, 'Low': 0})
        corr_cols = [c for c in ['contract_value', 'payment_delay', 'contract_duration',
                                  'dispute_status_num', 'breach_history_num', 'risk_category_num']
                     if c in corr_df.columns]
        if len(corr_cols) > 1:
            corr_matrix = corr_df[corr_cols].corr()
            fig_heat = px.imshow(corr_matrix, text_auto='.3f', aspect='auto',
                                 color_continuous_scale='RdBu_r', height=300,
                                 zmin=-1, zmax=1)
            fig_heat.update_layout(margin=dict(t=10, b=10, l=10, r=10), template='plotly_white')
            st.plotly_chart(fig_heat, width=True)
        else:
            st.info("Correlation requires numeric columns")
        st.markdown('</div>', unsafe_allow_html=True)

# ── TAB 3: Financial Impact ────────────────────────────────────
with tab3:
    r1c1, r1c2 = st.columns(2)
    with r1c1:
        st.markdown('<div class="chart-card"><h3>Contract Value by Risk Category</h3>', unsafe_allow_html=True)
        fig_box = px.box(filtered_df, x='risk_category', y='contract_value',
                         color='risk_category', color_discrete_map=COLOR_MAP,
                         category_orders={'risk_category': ['Low', 'Medium', 'High']},
                         points='outliers', height=400)
        fig_box.update_layout(margin=dict(t=10, b=10, l=10, r=10), template='plotly_white',
                              xaxis_title='Risk Category', yaxis_title='Contract Value ($)',
                              showlegend=False, yaxis_tickprefix='$', yaxis_tickformat=',')
        st.plotly_chart(fig_box, width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with r1c2:
        st.markdown('<div class="chart-card"><h3>Value at Risk Treemap</h3>', unsafe_allow_html=True)
        fig_tree = px.treemap(filtered_df, path=['risk_category', 'contract_type'],
                              values='contract_value', color='risk_category',
                              color_discrete_map=COLOR_MAP, height=400,
                              hover_data={'contract_value': ':$,.0f'})
        fig_tree.update_traces(textinfo='label+value', textfont_size=12)
        fig_tree.update_layout(margin=dict(t=10, b=10, l=10, r=10), template='plotly_white')
        st.plotly_chart(fig_tree, width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    r2c1, r2c2 = st.columns(2)
    with r2c1:
        st.markdown('<div class="chart-card"><h3>Contract Value vs Payment Delay</h3>', unsafe_allow_html=True)
        sample = filtered_df.sample(min(1500, len(filtered_df)), random_state=42) if len(filtered_df) > 1500 else filtered_df
        fig_scatter = px.scatter(sample, x='payment_delay', y='contract_value',
                                 color='risk_category', color_discrete_map=COLOR_MAP,
                                 size='contract_duration', hover_data=['contract_type', 'party_type'],
                                 size_max=15, opacity=0.55, height=400)
        fig_scatter.update_layout(margin=dict(t=10, b=10, l=10, r=10), template='plotly_white',
                                  xaxis_title='Payment Delay (days)', yaxis_title='Contract Value ($)',
                                  yaxis_tickprefix='$', yaxis_tickformat=',')
        st.plotly_chart(fig_scatter, width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with r2c2:
        st.markdown('<div class="chart-card"><h3>Sunburst: Region → Type → Risk</h3>', unsafe_allow_html=True)
        fig_sun = px.sunburst(filtered_df, path=['region', 'contract_type', 'risk_category'],
                              color='risk_category', color_discrete_map=COLOR_MAP, height=400)
        fig_sun.update_layout(margin=dict(t=10, b=10, l=10, r=10), template='plotly_white')
        st.plotly_chart(fig_sun, width=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ── TAB 4: Data Explorer ───────────────────────────────────────
with tab4:
    st.markdown('<div class="chart-card"><h3>Contract Data Table</h3>', unsafe_allow_html=True)

    sub_tab1, sub_tab2, sub_tab3 = st.tabs(["📄 Table View", "📊 Summary Stats", "📁 Upload New Data"])

    with sub_tab1:
        display_cols = ['contract_id', 'contract_type', 'contract_value', 'payment_delay',
                        'breach_history', 'dispute_status', 'risk_category', 'party_type', 'region']
        display_cols = [c for c in display_cols if c in filtered_df.columns]
        display_df = filtered_df[display_cols].copy()
        display_df['contract_value'] = display_df['contract_value'].apply(lambda x: f"${x:,.2f}")

        col_config = {}
        for col in display_df.columns:
            col_config[col] = st.column_config.TextColumn(col.replace('_', ' ').title(), width='medium')

        st.dataframe(
            display_df,
            width=True,
            height=450,
            column_config=col_config,
            hide_index=True
        )
        st.caption(f"Showing {len(display_df):,} of {len(filtered_df):,} records")

    with sub_tab2:
        c1, c2 = st.columns(2)
        with c1:
            num_cols = filtered_df.select_dtypes(include=[np.number]).columns.tolist()
            if num_cols:
                stats = filtered_df[num_cols].describe().T
                stats = stats[['count', 'mean', 'std', 'min', '25%', '50%', '75%', 'max']]
                stats = stats.round(2)
                st.markdown("**Numeric Summary**")
                st.dataframe(stats, width=True)

        with c2:
            cat_cols = filtered_df.select_dtypes(include=['object', 'category']).columns.tolist()
            if cat_cols:
                chosen = st.selectbox("Categorical Column", cat_cols)
                cat_stats = filtered_df[chosen].value_counts().reset_index()
                cat_stats.columns = [chosen, 'count']
                cat_stats['pct'] = (cat_stats['count'] / len(filtered_df) * 100).round(1).astype(str) + '%'
                st.markdown(f"**{chosen.replace('_', ' ').title()} Distribution**")
                st.dataframe(cat_stats, width=True, hide_index=True)

    with sub_tab3:
        st.markdown("### Upload New Dataset")
        st.info("Upload a CSV file with contract data. Required columns: contract_type, contract_value, payment_delay, dispute_status, risk_category")

        new_upload = st.file_uploader("Choose a CSV file", type=['csv'], key="upload2")
        if new_upload:
            try:
                new_data = pd.read_csv(new_upload)
                required = ['contract_type', 'contract_value', 'dispute_status']
                missing = [c for c in required if c not in new_data.columns]
                if missing:
                    st.error(f"Missing required columns: {', '.join(missing)}")
                else:
                    st.success(f"Loaded {len(new_data):,} records from {new_upload.name}")
                    if st.button("Apply This Dataset"):
                        st.session_state.df = new_data
                        st.session_state.source = new_upload.name
                        st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")

    st.markdown('</div>', unsafe_allow_html=True)

# ── TAB 5: Recommendations ─────────────────────────────────────
with tab5:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)

    risk_factors = []

    avg_delay = filtered_df['payment_delay'].mean() if 'payment_delay' in filtered_df.columns else 0
    if avg_delay > 30:
        risk_factors.append(('high', '⚠️ Payment Delay Alert',
                             f"Average payment delay is {avg_delay:.0f} days. Contracts with delays >30 days show elevated dispute risk. Implement automated payment reminders and escalation workflows."))
    elif avg_delay > 15:
        risk_factors.append(('med', '📅 Payment Monitoring',
                             f"Average payment delay is {avg_delay:.0f} days. Continue monitoring and establish early warning triggers at 30 days."))
    else:
        risk_factors.append(('low', '✅ Payment Health',
                             f"Average payment delay is {avg_delay:.0f} days — within healthy range. Maintain current processes."))

    high_val_pct = (filtered_df['contract_value'] > filtered_df['contract_value'].quantile(0.75)).mean() * 100 if 'contract_value' in filtered_df.columns else 0
    if high_val_pct > 30:
        risk_factors.append(('high', '💰 High-Value Concentration',
                             f"{high_val_pct:.0f}% of contracts are in the top value quartile. High-value contracts correlate with increased dispute risk. Implement tiered approval workflows."))
    else:
        risk_factors.append(('low', '💰 Value Distribution',
                             f"{high_val_pct:.0f}% of contracts are high-value. Standard approval processes are adequate."))

    breach_rate = (filtered_df['breach_history'] == 'Yes').mean() * 100 if 'breach_history' in filtered_df.columns else 0
    if breach_rate > 20:
        risk_factors.append(('high', '🔴 Breach History Risk',
                             f"{breach_rate:.0f}% of parties have prior breach history. Conduct enhanced due diligence and require additional guarantees."))
    else:
        risk_factors.append(('low', '🟢 Breach History',
                             f"Only {breach_rate:.0f}% have prior breach history. Continue standard background checks."))

    risky_types = []
    if 'contract_type' in filtered_df.columns and 'dispute_status' in filtered_df.columns:
        ct_risk = filtered_df.groupby('contract_type')['dispute_status'].apply(
            lambda x: (x == 'Yes').mean() * 100).sort_values(ascending=False)
        if not ct_risk.empty and ct_risk.iloc[0] > 20:
            risky_types = ct_risk[ct_risk > 20].index.tolist()
    if risky_types:
        risk_factors.append(('high', '📋 High-Risk Contract Types',
                             f"High dispute rates detected in: {', '.join(risky_types)}. Review templates, legal language, and approval processes for these types."))
    else:
        risk_factors.append(('low', '📋 Contract Types',
                             "No contract type shows abnormally high dispute risk. Continue periodic reviews."))

    risk_factors.append(('med', '📊 Portfolio Monitoring',
                         f"Your portfolio spans {filtered_df['region'].nunique() if 'region' in filtered_df.columns else 'N/A'} regions and {filtered_df['party_type'].nunique() if 'party_type' in filtered_df.columns else 'N/A'} party types. Establish quarterly risk review cadence and automated alerting for high-risk contracts."))

    for level, title, desc in risk_factors:
        cls = f"rec-{level}"
        st.markdown(f"""
        <div class="rec-card {cls}">
            <h4>{title}</h4>
            <p>{desc}</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.markdown("### 📌 Key Actions Summary")

    summary_cols = st.columns(3)
    with summary_cols[0]:
        st.metric("Contracts to Review", f"{kpis['high_risk']:,}", help="High-risk contracts needing attention")
    with summary_cols[1]:
        value_exposure = kpis['value_at_risk'] / kpis['total_value'] * 100 if kpis['total_value'] else 0
        st.metric("Value Exposure", f"{value_exposure:.1f}%", help="Percentage of total value at risk")
    with summary_cols[2]:
        st.metric("Recommendation Confidence", "High", help="Based on analysis of all risk factors")

    st.markdown('</div>', unsafe_allow_html=True)

# ── Footer ──────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;padding:1.5rem;color:#a0aec0;font-size:0.8rem;">
    Commercial Contract Dispute Risk Analytics • Built with Streamlit, Python &amp; Plotly
</div>
""", unsafe_allow_html=True)
