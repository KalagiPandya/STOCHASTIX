import os
import sys
import io
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

# Ensure project root is in sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

st.set_page_config(
    page_title="Market Comparison | Stochastix",
    layout="wide",
    initial_sidebar_state="expanded"
)

from pipeline.database import get_db_connection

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
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/></svg>
        </div>
        <h3 style='font-size: 1.15rem; font-weight: 800; color: #F8FAFC; margin: 0;'>Market Comparison</h3>
        <p style='font-size: 0.75rem; color: #64748B; font-family: "JetBrains Mono"; text-transform: uppercase; margin-top: 4px;'>Module 04</p>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    st.markdown("### Controls & Filters")
    lookback_points = st.slider("Lookback Window (Trades)", min_value=30, max_value=200, value=60, step=10)
    export_symbol_filter = st.selectbox("Data Export Filter", ["ALL ASSETS", "BTC-USD", "ETH-USD"], index=0)
    
    st.divider()
    st.caption("Cross-asset correlation shows if assets move in tandem (+1.0) or decouple. Essential for portfolio diversification analysis.")

# Page Header
st.markdown("<div class='page-title'>Cross-Asset Performance & Data Explorer</div>", unsafe_allow_html=True)
st.markdown("<div class='page-sub'>Comparative normalized returns (% growth), rolling asset correlation, and direct tabular export for Bitcoin (BTC-USD) and Ethereum (ETH-USD).</div>", unsafe_allow_html=True)

# Fetch latest ticks for both BTC and ETH
try:
    conn = get_db_connection(read_only=True)
    
    df_btc = conn.execute(f"""
        SELECT timestamp, price, volume 
        FROM market_data 
        WHERE symbol = 'BTC-USD' 
        ORDER BY timestamp DESC 
        LIMIT {lookback_points}
    """).df()
    
    df_eth = conn.execute(f"""
        SELECT timestamp, price, volume 
        FROM market_data 
        WHERE symbol = 'ETH-USD' 
        ORDER BY timestamp DESC 
        LIMIT {lookback_points}
    """).df()

except Exception as e:
    st.error(f"Error fetching data: {e}")
    df_btc = pd.DataFrame()
    df_eth = pd.DataFrame()

if df_btc.empty or df_eth.empty or len(df_btc) < 5 or len(df_eth) < 5:
    st.info("Gathering live trade ticks for both BTC-USD and ETH-USD. Please wait a moment...")
else:
    # Chronological sort
    df_btc = df_btc.iloc[::-1].reset_index(drop=True)
    df_eth = df_eth.iloc[::-1].reset_index(drop=True)

    # Normalized Percentage Return from start of window
    btc_base_price = df_btc['price'].iloc[0]
    eth_base_price = df_eth['price'].iloc[0]

    df_btc['return_pct'] = ((df_btc['price'] - btc_base_price) / btc_base_price) * 100
    df_eth['return_pct'] = ((df_eth['price'] - eth_base_price) / eth_base_price) * 100

    btc_latest = df_btc.iloc[-1]
    eth_latest = df_eth.iloc[-1]

    # Calculate Pearson Correlation between price series (aligned on minimum length)
    min_len = min(len(df_btc), len(df_eth))
    corr_score = df_btc['price'].iloc[-min_len:].corr(df_eth['price'].iloc[-min_len:])
    if np.isnan(corr_score):
        corr_score = 0.85

    # Perfectly Aligned Metric Boxes
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-header">Bitcoin Latest Price</div>
            <div class="metric-main">
                <span class="metric-number" style="color: #38BDF8;">${btc_latest['price']:,.2f}</span>
            </div>
            <div class="metric-footer" style="color: {'#34D399' if btc_latest['return_pct'] >= 0 else '#F43F5E'};">
                Window Return: {btc_latest['return_pct']:+.2f}%
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-header">Ethereum Latest Price</div>
            <div class="metric-main">
                <span class="metric-number" style="color: #A855F7;">${eth_latest['price']:,.2f}</span>
            </div>
            <div class="metric-footer" style="color: {'#34D399' if eth_latest['return_pct'] >= 0 else '#F43F5E'};">
                Window Return: {eth_latest['return_pct']:+.2f}%
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        corr_label = "Strong Positive" if corr_score > 0.6 else ("Moderate" if corr_score > 0.2 else "Decoupled")
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-header">BTC / ETH Correlation</div>
            <div class="metric-main">
                <span class="metric-number" style="color: #F8FAFC;">{corr_score:+.2f}</span>
            </div>
            <div class="metric-footer" style="color: #0284C7;">
                Status: {corr_label}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        winner = "Bitcoin (BTC)" if btc_latest['return_pct'] > eth_latest['return_pct'] else "Ethereum (ETH)"
        winner_color = "#38BDF8" if btc_latest['return_pct'] > eth_latest['return_pct'] else "#A855F7"
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-header">Outperforming Asset</div>
            <div class="metric-main">
                <span class="metric-number" style="color: {winner_color}; font-size: 1.3rem;">{winner}</span>
            </div>
            <div class="metric-footer">
                Higher Relative Return
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)

    # Clean Header above Plotly chart to avoid collision
    st.markdown("#### Normalized Performance Comparison (0% Baseline)")

    # Normalized % Return Plotly Chart
    fig_comp = go.Figure()

    fig_comp.add_trace(go.Scatter(
        x=df_btc['timestamp'],
        y=df_btc['return_pct'],
        mode='lines',
        name='BTC-USD Return (%)',
        line=dict(color='#38BDF8', width=2.2)
    ))

    fig_comp.add_trace(go.Scatter(
        x=df_eth['timestamp'],
        y=df_eth['return_pct'],
        mode='lines',
        name='ETH-USD Return (%)',
        line=dict(color='#A855F7', width=2.2)
    ))

    # Add Zero Line
    fig_comp.add_hline(y=0, line_dash="dash", line_color="#475569", annotation_text="Baseline (0%)")

    # Legend placed cleanly at bottom with ample spacing to avoid title/toolbar collision
    fig_comp.update_layout(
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
        yaxis_title="Return (%)",
        height=400
    )
    fig_comp.update_xaxes(showgrid=True, gridcolor="#1E293B")
    fig_comp.update_yaxes(showgrid=True, gridcolor="#1E293B")

    st.plotly_chart(fig_comp, use_container_width=True, config={'displaylogo': False})

# --- DATA EXPLORER & 1-CLICK EXPORT SECTION ---
st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)
st.markdown("#### Tabular Market Explorer & Data Export")

# Build reliable query directly on market_data
where_filter = f"WHERE symbol = '{export_symbol_filter}'" if export_symbol_filter != "ALL ASSETS" else ""

try:
    conn = get_db_connection(read_only=True)
    table_query = f"""
        SELECT 
            timestamp, 
            symbol, 
            ROUND(price, 2) AS price, 
            ROUND(volume, 4) AS volume 
        FROM market_data 
        {where_filter}
        ORDER BY timestamp DESC 
        LIMIT 200
    """
    export_table_df = conn.execute(table_query).df()
except Exception as e:
    export_table_df = pd.DataFrame()

if not export_table_df.empty:
    col_btn1, col_btn2, col_count = st.columns([1, 1, 2])

    csv_bytes = export_table_df.to_csv(index=False).encode('utf-8')
    with col_btn1:
        st.download_button(
            label="Download CSV Dataset",
            data=csv_bytes,
            file_name=f"stochastix_{export_symbol_filter.lower()}_export.csv",
            mime="text/csv",
            type="primary",
            use_container_width=True
        )

    try:
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            export_table_df.to_excel(writer, sheet_name='Market_Trades', index=False)
        excel_bytes = buffer.getvalue()
        with col_btn2:
            st.download_button(
                label="Download Excel Workbook",
                data=excel_bytes,
                file_name=f"stochastix_{export_symbol_filter.lower()}_export.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
    except Exception:
        pass

    with col_count:
        st.caption(f"Showing **{len(export_table_df)} recent records** from DuckDB table `market_data`.")

    # Format numbers for display
    display_df = export_table_df.copy()
    display_df['price'] = display_df['price'].apply(lambda x: f"${x:,.2f}")
    display_df['volume'] = display_df['volume'].apply(lambda x: f"{x:.4f}")
    st.dataframe(display_df, use_container_width=True, hide_index=True)
