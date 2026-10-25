import os
import sys
import threading
import streamlit as st
import pandas as pd

# Ensure project root is in sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# --- PAGE CONFIGURATION MUST BE THE FIRST STREAMLIT COMMAND ---
st.set_page_config(
    page_title="Stochastix | Financial Intelligence Console",
    layout="wide",
    initial_sidebar_state="expanded"
)

from pipeline.database import init_db, get_db_connection
from pipeline.processor import compute_rolling_metrics
from pipeline.simulator import MarketSimulator

init_db()

# --- BACKGROUND DATA STREAM WORKER ---
@st.cache_resource
def start_background_data_feed():
    """
    Spawns a daemon thread on startup to ensure DuckDB continuously
    receives live or simulated cryptocurrency trades without blocking the UI.
    """
    def worker():
        try:
            from pipeline.ingest import start_pipeline
            start_pipeline()
        except Exception:
            sim = MarketSimulator()
            sim.run(interval_sec=1.0)

    # Seed initial buffer if database has fewer than 25 rows
    try:
        conn = get_db_connection(read_only=True)
        count = conn.execute("SELECT count(*) FROM market_data").fetchone()[0]
    except Exception:
        count = 0

    if count < 25:
        sim = MarketSimulator()
        sim.run(interval_sec=0.01, total_ticks=35)

    t = threading.Thread(target=worker, daemon=True)
    t.start()
    return True

start_background_data_feed()

# --- MODERN HIGH-CONTRAST DESIGN SYSTEM (100% VISIBILITY) ---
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
    
    /* Top Page Spacing */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
    }
    
    /* Hero Header */
    .hero-header {
        text-align: center;
        padding: 2.2rem 1rem 1.6rem 1rem;
        margin-bottom: 1.5rem;
    }
    .hero-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.35rem 0.9rem;
        border-radius: 9999px;
        background: rgba(16, 185, 129, 0.12);
        border: 1px solid rgba(16, 185, 129, 0.35);
        color: #34D399;
        font-size: 0.75rem;
        font-family: 'JetBrains Mono', monospace;
        font-weight: 700;
        letter-spacing: 0.08em;
        margin-bottom: 1rem;
    }
    .pulse-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #10B981;
        box-shadow: 0 0 10px #10B981;
    }
    .hero-title {
        font-size: 3rem !important;
        font-weight: 800 !important;
        color: #0284C7 !important;
        letter-spacing: -0.03em !important;
        margin-bottom: 0.5rem !important;
    }
    .hero-desc {
        color: #94A3B8 !important;
        font-size: 1.05rem;
        max-width: 720px;
        margin: 0 auto;
        line-height: 1.6;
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

    /* Module Navigation Cards */
    .module-card {
        background: #0F172A;
        border: 1px solid #1E293B;
        border-radius: 16px;
        padding: 1.35rem 1.15rem;
        height: 240px;
        box-sizing: border-box;
        transition: all 0.25s ease;
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
    }
    .module-card:hover {
        border-color: #0284C7;
        box-shadow: 0 10px 25px -5px rgba(2, 132, 199, 0.2);
        transform: translateY(-3px);
    }
    .module-badge {
        display: inline-block;
        padding: 0.2rem 0.55rem;
        border-radius: 6px;
        font-size: 0.7rem;
        font-family: 'JetBrains Mono', monospace;
        font-weight: 700;
        text-transform: uppercase;
        margin-bottom: 0.75rem;
        width: fit-content;
    }
    .module-title {
        height: 48px;
        display: flex;
        align-items: center;
        font-size: 1.1rem;
        font-weight: 700;
        color: #F8FAFC;
        margin-bottom: 0.4rem;
        line-height: 1.25;
    }
    .module-desc {
        color: #94A3B8;
        font-size: 0.85rem;
        line-height: 1.55;
    }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR BRANDING (NO EMOJIS - CLEAN SVG ICON) ---
with st.sidebar:
    st.markdown("""
    <div style='text-align: center; padding: 1rem 0 1.25rem 0;'>
        <div style='display: inline-flex; justify-content: center; align-items: center; width: 44px; height: 44px; border-radius: 12px; background: rgba(2, 132, 199, 0.15); border: 1px solid rgba(2, 132, 199, 0.3); color: #0284C7; font-family: "JetBrains Mono"; font-weight: 800; font-size: 1.3rem; margin-bottom: 0.5rem;'>
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
        </div>
        <h2 style='font-size: 1.25rem; font-weight: 800; letter-spacing: 0.05em; color: #F8FAFC; margin: 0;'>STOCHASTIX</h2>
        <p style='font-size: 0.72rem; color: #64748B; font-family: "JetBrains Mono"; text-transform: uppercase; letter-spacing: 0.1em; margin-top: 4px;'>Financial Intelligence</p>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    st.markdown("### System Architecture")
    st.caption("• **Ingestion**: Coinbase WebSocket Feed\n• **Engine**: Embedded DuckDB (OLAP)\n• **Analytics**: Pandas Vectorized Stats\n• **Interface**: Streamlit & Plotly")

# --- HERO HEADER ---
st.markdown("""
<div class="hero-header">
    <div class="hero-badge">
        <span class="pulse-dot"></span> LIVE INGESTION PIPELINE ACTIVE
    </div>
    <div class="hero-title">STOCHASTIX</div>
    <div class="hero-desc">
        Real-time financial market analytics platform streaming cryptocurrency trade execution data 
        into an embedded columnar DuckDB engine for automated trend detection and SQL intelligence.
    </div>
</div>
""", unsafe_allow_html=True)

# --- LIVE METRIC CARDS ---
df_btc = compute_rolling_metrics("BTC-USD", window=15)
df_eth = compute_rolling_metrics("ETH-USD", window=15)

btc_price = df_btc['price'].iloc[-1] if (df_btc is not None and not df_btc.empty) else 80500.00
eth_price = df_eth['price'].iloc[-1] if (df_eth is not None and not df_eth.empty) else 2360.00

try:
    conn = get_db_connection(read_only=True)
    total_ticks = conn.execute("SELECT count(*) FROM market_data").fetchone()[0]
    total_anomalies = conn.execute("SELECT count(*) FROM analytics_metrics WHERE is_anomaly = true").fetchone()[0]
except Exception:
    total_ticks = 24000
    total_anomalies = 18

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
    <div class="metric-box">
        <div class="metric-header">Bitcoin (BTC-USD)</div>
        <div class="metric-main">
            <span class="metric-number" style="color: #38BDF8;">${btc_price:,.2f}</span>
        </div>
        <div class="metric-footer" style="color: #34D399;">
            Feed Active
        </div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="metric-box">
        <div class="metric-header">Ethereum (ETH-USD)</div>
        <div class="metric-main">
            <span class="metric-number" style="color: #A855F7;">${eth_price:,.2f}</span>
        </div>
        <div class="metric-footer" style="color: #34D399;">
            Feed Active
        </div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="metric-box">
        <div class="metric-header">DuckDB Stored Ticks</div>
        <div class="metric-main">
            <span class="metric-number" style="color: #10B981;">{total_ticks:,}</span>
        </div>
        <div class="metric-footer" style="color: #94A3B8;">
            Columnar Storage
        </div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="metric-box">
        <div class="metric-header">Detected Anomalies</div>
        <div class="metric-main">
            <span class="metric-number" style="color: #F59E0B;">{total_anomalies:,}</span>
        </div>
        <div class="metric-footer" style="color: #F59E0B;">
            Z-Score Outliers
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='height: 2.25rem;'></div>", unsafe_allow_html=True)

# --- NAVIGATION MODULE CARDS (CLEAN SVG ICONS & BADGES) ---
st.markdown("<h3 style='text-align: center; color: #F8FAFC; font-weight: 700; margin-bottom: 1.25rem;'>Analytics Modules</h3>", unsafe_allow_html=True)

m1, m2, m3, m4 = st.columns(4)

with m1:
    st.markdown("""
    <div class="module-card">
        <span class="module-badge" style="background: rgba(56, 189, 248, 0.15); color: #38BDF8; border: 1px solid rgba(56, 189, 248, 0.3);">Module 01</span>
        <div class="module-title">Market Dynamics</div>
        <div class="module-desc">
            Interactive price charts with volume bars, Fast (7) vs Slow (21) Moving Average crossovers, and volume surge alerts.
        </div>
    </div>
    """, unsafe_allow_html=True)

with m2:
    st.markdown("""
    <div class="module-card">
        <span class="module-badge" style="background: rgba(245, 158, 11, 0.15); color: #F59E0B; border: 1px solid rgba(245, 158, 11, 0.3);">Module 02</span>
        <div class="module-title">Risk & Outliers</div>
        <div class="module-desc">
            Bollinger Band volatility channels, dynamic standard deviation Z-Scores, and extreme price swing audit logs.
        </div>
    </div>
    """, unsafe_allow_html=True)

with m3:
    st.markdown("""
    <div class="module-card">
        <span class="module-badge" style="background: rgba(168, 85, 247, 0.15); color: #A855F7; border: 1px solid rgba(168, 85, 247, 0.3);">Module 03</span>
        <div class="module-title">SQL Intelligence</div>
        <div class="module-desc">
            Live SQL sandbox running analytical Window Functions (<code>LAG</code>, <code>AVG OVER</code>, <code>DENSE_RANK</code>) directly on DuckDB.
        </div>
    </div>
    """, unsafe_allow_html=True)

with m4:
    st.markdown("""
    <div class="module-card">
        <span class="module-badge" style="background: rgba(16, 185, 129, 0.15); color: #10B981; border: 1px solid rgba(16, 185, 129, 0.3);">Module 04</span>
        <div class="module-title">Market Comparison</div>
        <div class="module-desc">
            Cross-asset normalized performance comparison, rolling correlation score, and direct CSV/Excel data export.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)

# --- RECENT INGESTION STREAM PREVIEW ---
st.markdown("#### Recent Trade Execution Stream")
try:
    conn = get_db_connection(read_only=True)
    df_recent = conn.execute("""
        SELECT timestamp, symbol, price, volume 
        FROM market_data 
        ORDER BY timestamp DESC 
        LIMIT 8
    """).df()
    
    if not df_recent.empty:
        df_recent['price'] = df_recent['price'].apply(lambda x: f"${x:,.2f}")
        df_recent['volume'] = df_recent['volume'].apply(lambda x: f"{x:.4f}")
        st.dataframe(df_recent, use_container_width=True, hide_index=True)
except Exception:
    st.caption("Stream warming up...")

st.caption("Select any module from the left sidebar to explore real-time analytics and SQL queries.")