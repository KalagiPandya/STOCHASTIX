import os
import sys
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

# Ensure project root is in sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

st.set_page_config(
    page_title="Risk & Outliers | Stochastix",
    layout="wide",
    initial_sidebar_state="expanded"
)

from pipeline.database import get_db_connection
from pipeline.processor import compute_rolling_metrics

# Custom High-Contrast Styling (Pixel-Perfect Alignment & Spacing)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    .stApp {
        background-color: #0B0F19 !important;
        color: #F8FAFC !important;
    }
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
    }
    .page-title {
        font-size: 2.2rem !important;
        font-weight: 800 !important;
        color: #0284C7 !important;
        letter-spacing: -0.02em !important;
        margin-bottom: 0.35rem !important;
    }
    .page-sub {
        color: #94A3B8 !important;
        font-size: 0.95rem !important;
        margin-bottom: 1.5rem !important;
    }

    /* Pixel-Perfect Metric Cards */
    .metric-box {
        background: #0F172A;
        border: 1px solid #1E293B;
        border-radius: 14px;
        height: 135px;
        padding: 1rem 0.85rem;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        align-items: center;
        text-align: center;
        box-sizing: border-box;
        transition: all 0.2s ease;
    }
    .metric-box:hover {
        border-color: #0284C7;
        box-shadow: 0 8px 24px -6px rgba(2, 132, 199, 0.2);
    }
    .metric-header {
        height: 24px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #64748B;
        font-family: 'JetBrains Mono', monospace;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        width: 100%;
    }
    .metric-main {
        height: 48px;
        display: flex;
        align-items: center;
        justify-content: center;
        width: 100%;
    }
    .metric-number {
        font-size: 1.6rem;
        font-weight: 800;
        font-family: 'JetBrains Mono', monospace;
        line-height: 1;
        white-space: nowrap;
    }
    .metric-footer {
        height: 22px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.75rem;
        font-family: 'JetBrains Mono', monospace;
        color: #94A3B8;
        white-space: nowrap;
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("""
    <div style='text-align: center; padding: 1rem 0 1.25rem 0;'>
        <div style='display: inline-flex; justify-content: center; align-items: center; width: 44px; height: 44px; border-radius: 12px; background: rgba(2, 132, 199, 0.15); border: 1px solid rgba(2, 132, 199, 0.3); color: #0284C7; font-family: "JetBrains Mono"; font-weight: 800; font-size: 1.2rem; margin-bottom: 0.5rem;'>
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
        </div>
        <h3 style='font-size: 1.15rem; font-weight: 800; color: #F8FAFC; margin: 0;'>Risk & Outliers</h3>
        <p style='font-size: 0.75rem; color: #64748B; font-family: "JetBrains Mono"; text-transform: uppercase; margin-top: 4px;'>Module 02</p>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    selected_symbol = st.selectbox("Asset Filter", ["BTC-USD", "ETH-USD"], index=0)
    z_threshold = st.slider("Anomaly Z-Threshold (σ)", min_value=1.5, max_value=3.0, value=2.0, step=0.1)

    st.divider()
    st.caption("In a normal distribution, ~95% of data points fall within ±2 standard deviations. Any trade beyond this boundary is flagged as a statistical price anomaly.")

# Page Header
st.markdown("<div class='page-title'>Risk, Volatility & Outlier Profiling</div>", unsafe_allow_html=True)
st.markdown(f"<div class='page-sub'>Automated price channel monitoring using Bollinger Bands (±2σ) and dynamic Z-score outlier detection for <strong>{selected_symbol}</strong>.</div>", unsafe_allow_html=True)

df = compute_rolling_metrics(selected_symbol, window=40, anomaly_z_thresh=z_threshold)

if df is None or df.empty or len(df) < 5:
    st.warning("Gathering stream data for volatility modeling... Please wait.")
else:
    latest = df.iloc[-1]
    
    # Identify Anomaly Trades
    anomalies = df[df['is_anomaly'] == True]
    total_anomalies_count = len(anomalies)
    volatility_score = latest['volatility']
    curr_z_score = latest['z_score']
    
    # Upper & Lower Band spreads
    band_width = latest['bb_upper'] - latest['bb_lower']
    band_pct = (band_width / latest['price']) * 100 if latest['price'] > 0 else 0.0

    # Perfectly Aligned Metric Boxes
    r1, r2, r3, r4 = st.columns(4)
    with r1:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-header">Rolling Volatility</div>
            <div class="metric-main">
                <span class="metric-number" style="color: #38BDF8;">{volatility_score:.4f}</span>
            </div>
            <div class="metric-footer">
                Standard Deviation
            </div>
        </div>
        """, unsafe_allow_html=True)
    with r2:
        z_color = "#F59E0B" if abs(curr_z_score) > z_threshold else "#34D399"
        z_status = "Beyond Threshold" if abs(curr_z_score) > z_threshold else "Normal Channel"
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-header">Current Z-Score</div>
            <div class="metric-main">
                <span class="metric-number" style="color: {z_color};">{curr_z_score:+.2f}σ</span>
            </div>
            <div class="metric-footer" style="color: {z_color};">
                {z_status}
            </div>
        </div>
        """, unsafe_allow_html=True)
    with r3:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-header">Bollinger Bandwidth</div>
            <div class="metric-main">
                <span class="metric-number" style="color: #F8FAFC;">${band_width:,.2f}</span>
            </div>
            <div class="metric-footer">
                Spread: {band_pct:.2f}% of Price
            </div>
        </div>
        """, unsafe_allow_html=True)
    with r4:
        anom_color = "#F43F5E" if total_anomalies_count > 0 else "#10B981"
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-header">Active Anomalies</div>
            <div class="metric-main">
                <span class="metric-number" style="color: {anom_color};">{total_anomalies_count}</span>
            </div>
            <div class="metric-footer">
                Lookback: Last {len(df)} Trades
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)

    # Clean Header above the Plotly chart to avoid collision
    st.markdown("#### Volatility Channel & Outlier Breach Points")

    # Bollinger Bands Chart with Outlier Scatter Markers
    fig = go.Figure()

    # Upper Bollinger Band
    fig.add_trace(go.Scatter(
        x=df['timestamp'],
        y=df['bb_upper'],
        mode='lines',
        name='Upper Band (+2σ)',
        line=dict(color='rgba(245, 158, 11, 0.4)', width=1, dash='dash')
    ))

    # Lower Bollinger Band (with fill to Upper Band)
    fig.add_trace(go.Scatter(
        x=df['timestamp'],
        y=df['bb_lower'],
        mode='lines',
        name='Lower Band (-2σ)',
        line=dict(color='rgba(245, 158, 11, 0.4)', width=1, dash='dash'),
        fill='tonexty',
        fillcolor='rgba(245, 158, 11, 0.05)'
    ))

    # Rolling Mean (SMA)
    fig.add_trace(go.Scatter(
        x=df['timestamp'],
        y=df['sma_14'],
        mode='lines',
        name='Centerline (SMA-14)',
        line=dict(color='#94A3B8', width=1.5, dash='dot')
    ))

    # Actual Market Price
    fig.add_trace(go.Scatter(
        x=df['timestamp'],
        y=df['price'],
        mode='lines',
        name='Market Price',
        line=dict(color='#38BDF8', width=2)
    ))

    # Outlier Markers
    if not anomalies.empty:
        fig.add_trace(go.Scatter(
            x=anomalies['timestamp'],
            y=anomalies['price'],
            mode='markers',
            name='Anomaly Trigger',
            marker=dict(color='#F43F5E', size=10, symbol='diamond', line=dict(color='#FFFFFF', width=1.5))
        ))

    # Place legend cleanly at the bottom to avoid title/toolbar collision
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0F172A",
        plot_bgcolor="#0F172A",
        margin=dict(l=25, r=20, t=20, b=75),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.18,
            xanchor="center",
            x=0.5
        ),
        hovermode="x unified",
        height=480
    )
    fig.update_xaxes(showgrid=True, gridcolor="#1E293B")
    fig.update_yaxes(showgrid=True, gridcolor="#1E293B")

    st.plotly_chart(fig, use_container_width=True, config={'displaylogo': False})

    # 2 Column Section: Distribution Histogram & Outlier Audit Log
    col_hist, col_log = st.columns([1, 1.2])

    with col_hist:
        st.markdown("#### Price Clustering Distribution")
        fig_hist = px.histogram(
            df,
            x='price',
            nbins=20,
            color_discrete_sequence=['#38BDF8']
        )
        fig_hist.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0F172A",
            plot_bgcolor="#0F172A",
            margin=dict(l=15, r=15, t=15, b=15),
            height=300,
            showlegend=False
        )
        fig_hist.update_xaxes(showgrid=True, gridcolor="#1E293B")
        fig_hist.update_yaxes(showgrid=True, gridcolor="#1E293B")
        st.plotly_chart(fig_hist, use_container_width=True)

    with col_log:
        st.markdown("#### Anomaly & Outlier Audit Log")
        if anomalies.empty:
            st.info("No statistical outliers detected in current lookback window. Trading is operating within expected volatility bands.")
        else:
            log_df = anomalies[['timestamp', 'price', 'z_score', 'volatility']].copy()
            log_df['explanation'] = np.where(
                log_df['z_score'] > 0,
                "Price surged above upper +2σ boundary",
                "Flash price dip below lower -2σ boundary"
            )
            log_df['price'] = log_df['price'].apply(lambda x: f"${x:,.2f}")
            log_df['z_score'] = log_df['z_score'].apply(lambda x: f"{x:+.2f}σ")
            log_df['volatility'] = log_df['volatility'].apply(lambda x: f"{x:.4f}")
            
            st.dataframe(log_df.iloc[::-1], use_container_width=True, hide_index=True)
