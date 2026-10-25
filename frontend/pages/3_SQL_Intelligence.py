import os
import sys
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Ensure project root is in sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from pipeline.database import get_db_connection

st.set_page_config(
    page_title="SQL Intelligence | Stochastix",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom High-Contrast Styling (Clean Dark Theme - 100% Text Visibility)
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
    .tip-box {
        background: rgba(2, 132, 199, 0.08);
        border: 1px solid rgba(2, 132, 199, 0.25);
        border-radius: 12px;
        padding: 1rem 1.25rem;
        color: #E2E8F0;
        font-size: 0.88rem;
        line-height: 1.6;
        margin-bottom: 1.25rem;
    }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("""
    <div style='text-align: center; padding: 1rem 0 1.25rem 0;'>
        <div style='display: inline-flex; justify-content: center; align-items: center; width: 44px; height: 44px; border-radius: 12px; background: rgba(2, 132, 199, 0.15); border: 1px solid rgba(2, 132, 199, 0.3); color: #0284C7; font-family: "JetBrains Mono"; font-weight: 800; font-size: 1.2rem; margin-bottom: 0.5rem;'>
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>
        </div>
        <h3 style='font-size: 1.15rem; font-weight: 800; color: #F8FAFC; margin: 0;'>SQL Intelligence</h3>
        <p style='font-size: 0.75rem; color: #64748B; font-family: "JetBrains Mono"; text-transform: uppercase; margin-top: 4px;'>Module 03</p>
    </div>
    """, unsafe_allow_html=True)
    st.divider()
    st.markdown("### DuckDB Tables")
    st.code("• market_data (ticks)\n• analytics_metrics\n• alerts", language="text")
    st.divider()
    st.caption("Window functions (OVER (...)) calculate rolling aggregations across rows without collapsing the result into a single row.")

# Header
st.markdown("<div class='page-title'>Advanced SQL Intelligence & Analytics Sandbox</div>", unsafe_allow_html=True)
st.markdown("<div class='page-sub'>Interactive execution of production-grade analytical SQL queries (Window Functions, CTEs, Aggregations) live on the embedded DuckDB database.</div>", unsafe_allow_html=True)

# Pre-defined Master-Level SQL Queries
PREBUILT_QUERIES = {
    "1. Rolling 10-Trade Moving Average (AVG OVER Window Function)": {
        "sql": """SELECT 
    timestamp, 
    symbol, 
    ROUND(price, 2) AS price, 
    ROUND(AVG(price) OVER (
        PARTITION BY symbol 
        ORDER BY timestamp 
        ROWS BETWEEN 9 PRECEDING AND CURRENT ROW
    ), 2) AS rolling_10_avg 
FROM market_data 
ORDER BY timestamp DESC 
LIMIT 30;""",
        "tip": "<strong>Why Interviewers Ask This</strong>: Shows how to smooth high-frequency noise using a sliding frame <code>ROWS BETWEEN 9 PRECEDING AND CURRENT ROW</code> without slow self-joins.",
        "chart_type": "line"
    },
    "2. Trade-over-Trade Price Momentum (LAG OVER Window Function & CTE)": {
        "sql": """WITH price_stream AS (
    SELECT 
        timestamp, 
        symbol, 
        price, 
        LAG(price, 1) OVER (PARTITION BY symbol ORDER BY timestamp) AS prev_price 
    FROM market_data
)
SELECT 
    timestamp, 
    symbol, 
    ROUND(price, 2) AS current_price, 
    ROUND(prev_price, 2) AS previous_price, 
    ROUND(price - prev_price, 2) AS price_delta, 
    ROUND(((price - prev_price) / prev_price) * 100, 3) AS return_pct 
FROM price_stream 
WHERE prev_price IS NOT NULL 
ORDER BY timestamp DESC 
LIMIT 25;""",
        "tip": "<strong>Why Interviewers Ask This</strong>: Shows how to compare a row with its immediately preceding row using <code>LAG()</code> to calculate tick-by-tick percentage returns.",
        "chart_type": "bar_momentum"
    },
    "3. Top 5 Largest Trades by Volume Leaderboard (DENSE_RANK Window Function)": {
        "sql": """WITH ranked_trades AS (
    SELECT 
        timestamp, 
        symbol, 
        ROUND(price, 2) AS price, 
        ROUND(volume, 4) AS volume, 
        DENSE_RANK() OVER (PARTITION BY symbol ORDER BY volume DESC) AS volume_rank 
    FROM market_data
)
SELECT timestamp, symbol, price, volume, volume_rank 
FROM ranked_trades 
WHERE volume_rank <= 5 
ORDER BY symbol, volume_rank;""",
        "tip": "<strong>Why Interviewers Ask This</strong>: Standard ranking question. Demonstrates how to partition data by asset and isolate the top-N records using <code>DENSE_RANK()</code>.",
        "chart_type": "bar_rank"
    },
    "4. 1-Minute OHLC & Volume Aggregation (Time-Bucket GROUP BY)": {
        "sql": """SELECT 
    date_trunc('minute', timestamp) AS trade_minute, 
    symbol, 
    ROUND(MIN(price), 2) AS low_price, 
    ROUND(MAX(price), 2) AS high_price, 
    ROUND(AVG(price), 2) AS avg_price, 
    ROUND(SUM(volume), 4) AS total_volume, 
    COUNT(*) AS total_trades 
FROM market_data 
GROUP BY trade_minute, symbol 
ORDER BY trade_minute DESC 
LIMIT 15;""",
        "tip": "<strong>Why Interviewers Ask This</strong>: Shows how raw transaction streams are rolled up into 1-minute financial intervals for business reporting.",
        "chart_type": "ohlc_summary"
    }
}

tab_prebuilt, tab_custom = st.tabs(["Curated Interview SQL Queries", "Custom SQL Sandbox"])

with tab_prebuilt:
    selected_query_title = st.selectbox("Select Business Query Showcase", list(PREBUILT_QUERIES.keys()))
    query_info = PREBUILT_QUERIES[selected_query_title]

    st.markdown(f"<div class='tip-box'>{query_info['tip']}</div>", unsafe_allow_html=True)
    
    st.markdown("##### Executed SQL Syntax (DuckDB)")
    st.code(query_info["sql"], language="sql")

    # Run Query with safe error handling
    try:
        conn = get_db_connection(read_only=True)
        res_df = conn.execute(query_info["sql"]).df()

        if res_df.empty:
            st.info("No records returned yet. Ingestion pipeline is warming up.")
        else:
            col_tbl, col_viz = st.columns([1.1, 1])

            with col_tbl:
                st.markdown("##### Result Table")
                st.dataframe(res_df, use_container_width=True, hide_index=True)

            with col_viz:
                st.markdown("##### Live Chart Visualization")
                chart_kind = query_info["chart_type"]

                if chart_kind == "line":
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(x=res_df['timestamp'], y=res_df['price'], name='Price', line=dict(color='#38BDF8', width=1.5)))
                    fig.add_trace(go.Scatter(x=res_df['timestamp'], y=res_df['rolling_10_avg'], name='10-Trade Rolling Avg', line=dict(color='#F59E0B', width=2, dash='dash')))
                    fig.update_layout(template="plotly_dark", paper_bgcolor="#0F172A", plot_bgcolor="#0F172A", margin=dict(l=10, r=10, t=20, b=10), height=320)
                    st.plotly_chart(fig, use_container_width=True, config={'displaylogo': False})

                elif chart_kind == "bar_momentum":
                    st.caption("Tick-by-Tick Return (%)")
                    colors = ['#34D399' if r >= 0 else '#F43F5E' for r in res_df['return_pct']]
                    fig = go.Figure(go.Bar(x=res_df['timestamp'], y=res_df['return_pct'], marker=dict(color=colors)))
                    fig.update_layout(template="plotly_dark", paper_bgcolor="#0F172A", plot_bgcolor="#0F172A", margin=dict(l=10, r=10, t=10, b=10), height=300)
                    st.plotly_chart(fig, use_container_width=True, config={'displaylogo': False})

                elif chart_kind == "bar_rank":
                    st.caption("Top 5 Trade Volumes by Asset")
                    fig = px.bar(res_df, x='volume_rank', y='volume', color='symbol', barmode='group', color_discrete_sequence=['#38BDF8', '#A855F7'])
                    fig.update_layout(template="plotly_dark", paper_bgcolor="#0F172A", plot_bgcolor="#0F172A", margin=dict(l=10, r=10, t=10, b=10), height=300)
                    st.plotly_chart(fig, use_container_width=True, config={'displaylogo': False})

                elif chart_kind == "ohlc_summary":
                    st.caption("Aggregated Volume per Minute")
                    fig = px.bar(res_df, x='trade_minute', y='total_volume', color='symbol', color_discrete_sequence=['#38BDF8', '#10B981'])
                    fig.update_layout(template="plotly_dark", paper_bgcolor="#0F172A", plot_bgcolor="#0F172A", margin=dict(l=10, r=10, t=10, b=10), height=300)
                    st.plotly_chart(fig, use_container_width=True, config={'displaylogo': False})

    except Exception as err:
        st.error(f"SQL Execution Error: {err}")

with tab_custom:
    st.markdown("#### Run Custom SQL Query")
    st.caption("Write any custom SQL query against the embedded DuckDB tables.")
    
    default_custom = "SELECT symbol, count(*) as trade_count, round(avg(price), 2) as mean_price, round(max(price) - min(price), 2) as price_range FROM market_data GROUP BY symbol;"
    user_sql = st.text_area("SQL Input Area", value=default_custom, height=110)

    if st.button("Execute Query", type="primary"):
        try:
            conn = get_db_connection(read_only=True)
            custom_df = conn.execute(user_sql).df()
            
            st.success(f"Returned {len(custom_df)} rows successfully!")
            st.dataframe(custom_df, use_container_width=True)
        except Exception as e:
            st.error(f"Query Failed: {e}")
