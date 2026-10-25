import os
import sys
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

# Ensure project root is in sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

st.set_page_config(
    page_title="Market Dynamics | Stochastix",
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
    .metric-pill {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 0.4rem 0.95rem;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-family: 'JetBrains Mono', monospace;
        font-weight: 800;
        letter-spacing: 0.05em;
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
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>
        </div>
        <h3 style='font-size: 1.15rem; font-weight: 800; color: #F8FAFC; margin: 0;'>Market Dynamics</h3>
        <p style='font-size: 0.75rem; color: #64748B; font-family: "JetBrains Mono"; text-transform: uppercase; margin-top: 4px;'>Module 01</p>
    </div>
    """, unsafe_allow_html=True)
    st.divider()
    
    selected_asset = st.selectbox("Select Asset Feed", ["BTC-USD", "ETH-USD"], index=0)
    window_lookback = st.slider("Lookback Window (Trades)", min_value=30, max_value=150, value=60, step=10)
    
    st.divider()
    st.caption("Moving average crossovers are simple trend filters. When Fast SMA crosses above Slow SMA, short-term buyers are driving the price higher.")

# Page Header
st.markdown("<div class='page-title'>Market Dynamics & Trend Momentum</div>", unsafe_allow_html=True)
st.markdown(f"<div class='page-sub'>Live price trajectory, moving average trend crossover signals, and volume surge analysis for <strong>{selected_asset}</strong>.</div>", unsafe_allow_html=True)

# Fetch data from DuckDB
try:
    conn = get_db_connection(read_only=True)
    query = f"""
        SELECT timestamp, symbol, price, volume 
        FROM market_data 
        WHERE symbol = '{selected_asset}' 
        ORDER BY timestamp DESC 
        LIMIT {window_lookback}
    """
    df = conn.execute(query).df()
except Exception:
    df = pd.DataFrame()

if df.empty or len(df) < 5:
    st.warning(f"Connecting to live feed for {selected_asset}... Ingesting initial ticks.")
else:
    # Sort chronologically (oldest to newest)
    df = df.iloc[::-1].reset_index(drop=True)
    
    # Calculate Fast SMA (7) and Slow SMA (21)
    df['fast_sma'] = df['price'].rolling(window=min(7, len(df)), min_periods=1).mean()
    df['slow_sma'] = df['price'].rolling(window=min(21, len(df)), min_periods=1).mean()
    df['avg_volume'] = df['volume'].rolling(window=min(15, len(df)), min_periods=1).mean()
    
    latest = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else latest
    
    price_change = latest['price'] - prev['price']
    pct_change = (price_change / prev['price']) * 100 if prev['price'] > 0 else 0.0
    
    # Determine Momentum Signal
    is_bullish = latest['fast_sma'] > latest['slow_sma']
    momentum_badge = "BULLISH" if is_bullish else "BEARISH"
    momentum_color = "#34D399" if is_bullish else "#F43F5E"
    momentum_bg = "rgba(52, 211, 153, 0.15)" if is_bullish else "rgba(244, 63, 94, 0.15)"
    
    # Volume Surge Detection (Trade volume > 2x average volume)
    is_volume_surge = latest['volume'] > (2.0 * latest['avg_volume']) if latest['avg_volume'] > 0 else False

    # Perfectly Aligned Metric Boxes (Exact Same Height & Baseline)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-header">Current Price ({selected_asset})</div>
            <div class="metric-main">
                <span class="metric-number" style="color: #38BDF8;">${latest['price']:,.2f}</span>
            </div>
            <div class="metric-footer" style="color: {'#34D399' if price_change >= 0 else '#F43F5E'};">
                {'+' if price_change >= 0 else ''}{price_change:,.2f} ({pct_change:+.2f}%)
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-header">Fast SMA (7-Period)</div>
            <div class="metric-main">
                <span class="metric-number" style="color: #F8FAFC;">${latest['fast_sma']:,.2f}</span>
            </div>
            <div class="metric-footer">
                Slow SMA: ${latest['slow_sma']:,.2f}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-header">Trend Momentum</div>
            <div class="metric-main">
                <span class="metric-pill" style="background: {momentum_bg}; color: {momentum_color}; border: 1px solid {momentum_color};">
                    {momentum_badge}
                </span>
            </div>
            <div class="metric-footer" style="color: {momentum_color};">
                Fast {'>' if is_bullish else '<'} Slow SMA
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        vol_status = "SURGE (>2x Avg)" if is_volume_surge else "Normal Flow"
        vol_color = "#F59E0B" if is_volume_surge else "#94A3B8"
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-header">Volume Activity</div>
            <div class="metric-main">
                <span class="metric-number" style="color: {vol_color};">{latest['volume']:.4f}</span>
            </div>
            <div class="metric-footer" style="color: {vol_color};">
                {vol_status}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)

    # Clean Header above the Plotly chart to avoid collision
    st.markdown("#### Price Trajectory & Volume Flow")

    # Interactive Dual-Chart (Price + Volume Subplots)
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.08,
        row_heights=[0.72, 0.28]
    )

    # 1. Price Line
    fig.add_trace(
        go.Scatter(
            x=df['timestamp'],
            y=df['price'],
            mode='lines+markers',
            name='Market Price',
            line=dict(color='#38BDF8', width=2),
            marker=dict(size=4)
        ),
        row=1, col=1
    )

    # 2. Fast SMA Line
    fig.add_trace(
        go.Scatter(
            x=df['timestamp'],
            y=df['fast_sma'],
            mode='lines',
            name='Fast SMA (7)',
            line=dict(color='#34D399', width=1.8, dash='solid')
        ),
        row=1, col=1
    )

    # 3. Slow SMA Line
    fig.add_trace(
        go.Scatter(
            x=df['timestamp'],
            y=df['slow_sma'],
            mode='lines',
            name='Slow SMA (21)',
            line=dict(color='#F59E0B', width=1.8, dash='dash')
        ),
        row=1, col=1
    )

    # 4. Volume Bar Chart
    vol_colors = ['#34D399' if p >= df['price'].iloc[max(0, i-1)] else '#F43F5E' for i, p in enumerate(df['price'])]
    fig.add_trace(
        go.Bar(
            x=df['timestamp'],
            y=df['volume'],
            name='Trade Volume',
            marker=dict(color=vol_colors, opacity=0.85)
        ),
        row=2, col=1
    )

    # 5. Average Volume Benchmark Line
    fig.add_trace(
        go.Scatter(
            x=df['timestamp'],
            y=df['avg_volume'],
            mode='lines',
            name='Avg Volume (15)',
            line=dict(color='#94A3B8', width=1.2, dash='dot')
        ),
        row=2, col=1
    )

    # Legend placed cleanly at bottom with ample spacing to avoid title/toolbar collision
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
        height=520
    )
    fig.update_xaxes(showgrid=True, gridcolor="#1E293B")
    fig.update_yaxes(showgrid=True, gridcolor="#1E293B")

    st.plotly_chart(fig, use_container_width=True, config={'displaylogo': False})

    # Recent Trade Flow Inspection Table
    st.markdown("#### Recent Execution Log & Trend Indicators")
    display_df = df.tail(10)[['timestamp', 'symbol', 'price', 'volume', 'fast_sma', 'slow_sma']].copy()
    display_df['trend'] = np.where(display_df['fast_sma'] > display_df['slow_sma'], "Bullish", "Bearish")
    display_df['price'] = display_df['price'].apply(lambda x: f"${x:,.2f}")
    display_df['fast_sma'] = display_df['fast_sma'].apply(lambda x: f"${x:,.2f}")
    display_df['slow_sma'] = display_df['slow_sma'].apply(lambda x: f"${x:,.2f}")
    display_df['volume'] = display_df['volume'].apply(lambda x: f"{x:.4f}")

    st.dataframe(display_df.iloc[::-1], use_container_width=True, hide_index=True)
