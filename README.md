<div align="center">

<!--  ╔══════════════════════════════════════════════════════════╗
      ║              STOCHASTIX  —  HERO HEADER                 ║
      ╚══════════════════════════════════════════════════════════╝  -->

<img src="https://capsule-render.vercel.app/api?type=venom&color=0:0d0221,30:1a0533,60:2d1b69,85:4c1d95,100:7c3aed&height=260&section=header&text=STOCHASTIX&fontSize=72&fontColor=e9d5ff&fontAlignY=42&desc=Real-Time%20Financial%20Analytics%20%E2%80%94%20Live%20Streams%20%C2%B7%20DuckDB%20%C2%B7%20SQL%20Intelligence&descAlignY=65&descSize=15&fontStyle=bold&animation=twinkling" width="100%"/>

<br/>

<!-- ── Core Stack Badges ── -->
[![Python](https://img.shields.io/badge/Python_3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io)
[![DuckDB](https://img.shields.io/badge/DuckDB-OLAP_Engine-FFC832?style=flat-square&logo=duckdb&logoColor=black)](https://duckdb.org)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive_Charts-3F4F75?style=flat-square&logo=plotly&logoColor=white)](https://plotly.com)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Tests](https://img.shields.io/badge/Tests-6_Passing-10B981?style=flat-square&logo=pytest&logoColor=white)](tests/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker&logoColor=white)](docker-compose.yml)

<br/>

> **Stochastix** is an end-to-end real-time financial market analytics platform. It streams live cryptocurrency trades from public exchange feeds directly into an embedded **DuckDB** columnar database, automatically calculates statistical momentum indicators and volatility risk channels, and surfaces interactive analytical visualizations and SQL window functions through a modern dark-mode **Streamlit** console.

<br/>

</div>

---

## 📌 Problem Solved

In traditional financial reporting, analytics teams rely on overnight **batch ETL jobs**. Data analysts often query databases that are 12 to 24 hours stale, making it impossible to detect sudden market flash crashes, volume anomalies, or moving average trend shifts as they happen.

**Stochastix eliminates the batch bottleneck:**
- **Zero-Latency Ingestion**: Ingests live tick-by-tick trades over WebSockets into local storage.
- **Embedded Columnar Analytics**: Uses **DuckDB** as an in-process OLAP engine, executing analytical SQL aggregations across 50,000+ ticks in milliseconds without database server overhead.
- **Practical Statistical Profiling**: Replaces unpredictable black-box ML models with transparent, battle-tested statistical indicators (Bollinger Bands $\pm 2\sigma$, Z-Scores, and Moving Average Crossovers) that any data analyst can easily explain during placement interviews.

---

## ⚡ Quick Start

### 1. Clone & Install Dependencies

```bash
git clone https://github.com/KalagiPandya/stochastix.git
cd stochastix

# Create and activate virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Launch the Application

```bash
python -m streamlit run frontend/app.py
```

👉 Open browser at: **`http://localhost:8501`**  
*(The application automatically seeds the DuckDB database with real trade history and connects to live WebSocket feeds).*

---

## 🏗️ System Architecture & Data Flow

```text
┌────────────────────────────────┐        ┌───────────────────────────────────┐
│ Coinbase Exchange WebSocket    │  -OR-  │ Market Simulator (Fallback Engine)│
│ (wss://ws-feed.exchange...)    │        │ (Offline Synthetic Generator)     │
└───────────────┬────────────────┘        └─────────────────┬─────────────────┘
                │                                           │
                └───────────────────┬───────────────────────┘
                                    │ Real-Time JSON Trades
                                    ▼
                      ┌───────────────────────────┐
                      │ pipeline/ingest.py        │
                      │ (Auto-Reconnect & Buffer) │
                      └─────────────┬─────────────┘
                                    │ Clean Ticks (timestamp, symbol, price, volume)
                                    ▼
                      ┌───────────────────────────┐
                      │ Embedded DuckDB           │
                      │ (stochastix.db)           │
                      │ • market_data             │
                      │ • analytics_metrics       │
                      │ • alerts                  │
                      └─────────────┬─────────────┘
                                    │ Vectorized SQL / Pandas
                                    ▼
                      ┌───────────────────────────┐
                      │ pipeline/processor.py     │
                      │ • Fast (7) & Slow (21) SMA│
                      │ • Rolling Volatility (σ)  │
                      │ • Dynamic Z-Score (±2.0σ) │
                      │ • Bollinger Bands & VWAP  │
                      └─────────────┬─────────────┘
                                    │
                                    ▼
                      ┌───────────────────────────┐
                      │ Streamlit Analytics App   │
                      │ (http://localhost:8501)   │
                      │ • Executive Console       │
                      │ • 1. Market Dynamics      │
                      │ • 2. Risk & Outliers      │
                      │ • 3. SQL Intelligence     │
                      │ • 4. Market Comparison    │
                      └───────────────────────────┘
```

---

## 📊 Streamlit Analytics Modules

The user interface is designed with a high-contrast dark theme, pixel-perfect baseline card alignment, and collision-free Plotly charts across **4 core modules**:

### 🏠 Executive Command Center (`frontend/app.py`)
* **Real-Time KPI Cards**: Bitcoin (BTC-USD) price, Ethereum (ETH-USD) price, total DuckDB stored tick counter, and active statistical anomaly counter.
* **Pipeline Health Badge**: Live visual indicator verifying active background streaming.
* **Analytics Module Gateway**: Symmetrical, equal-height navigation cards directing users to each analytical view.
* **Recent Execution Stream**: Live table showing the latest ticks committed to DuckDB.

---

### 📈 Module 01: Market Dynamics (`frontend/pages/1_Market_Dynamics.py`)
* **Trend Momentum Signal**: Automatically compares Fast SMA (7) vs Slow SMA (21) to generate clear trend status badges:
  - 🟢 **BULLISH** (Fast > Slow): Short-term buyers are driving price upward.
  - 🔴 **BEARISH** (Fast < Slow): Short-term sellers are dominating the order flow.
* **Dual-Axis Subplots**: Price trajectory with moving average overlays on top, alongside color-coded buy/sell volume bars and rolling average volume benchmarks below.
* **Volume Surge Detector**: Instantly flags institutional trade bursts where volume exceeds $2\times$ the rolling average.

---

### ⚡ Module 02: Risk & Outlier Profiling (`frontend/pages/2_Risk_and_Outliers.py`)
* **Bollinger Bands ($\pm 2\sigma$)**: Dynamically tracks the normal volatility price envelope (14-period SMA centerline with upper and lower bands).
* **Statistical Anomaly Triggers**: Marks price outlier breach points with red diamond markers whenever a trade breaks outside the $2\sigma$ channel.
* **Price Distribution Histogram**: Visualizes price frequency clustering to reveal price consolidation vs sudden breakouts.
* **Plain-English Audit Log**: Explains why each anomaly was triggered (exact price, threshold breach, and standard deviation distance).

---

### 🔍 Module 03: SQL Intelligence Sandbox (`frontend/pages/3_SQL_Intelligence.py`)
* **Interactive DuckDB Window Functions**:
  1. **Rolling Moving Average (`AVG() OVER`)**: 10-trade moving average calculated over sliding window frames (`ROWS BETWEEN 9 PRECEDING AND CURRENT ROW`) without expensive self-joins.
  2. **Tick-over-Tick Momentum (`LAG() OVER`)**: Calculates price deltas and percentage returns against immediately preceding trades using Common Table Expressions (CTEs).
  3. **Trade Leaderboard (`DENSE_RANK() OVER`)**: Ranks the top 5 largest trades by volume partitioned across each asset.
  4. **Time-Bucket Aggregation (`GROUP BY`)**: Aggregates tick streams into 1-minute OHLC summary records.
* **Interactive Result Visualization**: Auto-renders interactive Plotly charts directly from SQL outputs.
* **Custom SQL Sandbox**: Allows analysts to type and run arbitrary SQL queries live against the DuckDB database.

---

### ⚖️ Module 04: Market Comparison & Data Explorer (`frontend/pages/4_Market_Comparison.py`)
* **Normalized % Performance**: Normalizes BTC-USD and ETH-USD prices to a **0% baseline**, allowing true apples-to-apples comparison of relative performance over any lookback window.
* **Rolling Asset Correlation**: Computes Pearson correlation to determine whether assets are moving in sync (+1.0) or decoupling.
* **Outperforming Asset Detector**: Highlights which asset is currently leading relative return.
* **1-Click Direct Export**: Export live DuckDB tabular datasets directly to **CSV** or **Excel (.xlsx)** format.

---

## 💡 Practical Quantitative Metrics (Intuitive & Interview-Friendly)

| Indicator | Formula / Logic | What It Means in Simple English |
| :--- | :--- | :--- |
| **Simple Moving Average (SMA)** | $\text{SMA}_n = \frac{1}{n} \sum_{i=1}^n P_i$ | Filters out random noise to reveal true trend direction. |
| **Fast vs Slow SMA Crossover** | $\text{SMA}_7 \text{ vs } \text{SMA}_{21}$ | When Fast crosses above Slow, momentum is Bullish; when Fast drops below, momentum is Bearish. |
| **Rolling Volatility ($\sigma$)** | Rolling Standard Deviation | Measures how violently prices are swinging. Higher $\sigma$ means higher risk. |
| **Dynamic Z-Score** | $Z = \frac{\text{Price} - \text{Mean}}{\sigma}$ | Measures how many standard deviations the price is from average. $\|Z\| > 2.0$ represents a statistical anomaly. |
| **Bollinger Bands** | $\text{SMA}_{14} \pm 2\sigma$ | ~95% of normal trades fall within this channel. Trades outside represent extreme price swings. |
| **Volume Surge** | $\text{Volume} > 2 \times \text{Avg Volume}$ | Detects sudden institutional liquidity entering or exiting the market. |

---

## 🗄️ Database Architecture (DuckDB)

DuckDB runs as an embedded **columnar OLAP database** inside the application, stored locally in [`stochastix.db`](file:///c:/Users/pandy/Desktop/DAIICT-PLACEMENT/Project/Stochastix/stochastix.db).

```sql
-- 1. Raw Market Ticks
CREATE TABLE market_data (
    timestamp TIMESTAMP,
    symbol VARCHAR,
    price DOUBLE,
    volume DOUBLE
);

-- 2. Quantitative Analytics
CREATE TABLE analytics_metrics (
    timestamp TIMESTAMP,
    symbol VARCHAR,
    sma_14 DOUBLE,
    volatility DOUBLE,
    z_score DOUBLE,
    is_anomaly BOOLEAN
);

-- 3. Risk & Outlier Alerts
CREATE TABLE alerts (
    timestamp TIMESTAMP,
    symbol VARCHAR,
    alert_type VARCHAR,
    message VARCHAR,
    severity VARCHAR
);
```

### Why DuckDB over PostgreSQL / MySQL?
1. **Columnar Storage**: Scanning 50,000 prices to compute an average only reads the `price` column from disk, delivering **50x–100x faster analytical execution**.
2. **Zero-Copy Memory Handover**: DuckDB converts query results directly into Pandas DataFrames in memory in milliseconds via Apache Arrow.
3. **Serverless & Embedded**: Runs natively inside Python without needing a separate database server daemon or port management.

---

## 🎯 ₹10 LPA+ Data Analyst Interview Talking Points

### 1. "Can you walk me through your project architecture?"
> *"I built **Stochastix**, a real-time financial market analytics platform. It streams high-frequency cryptocurrency trades (BTC-USD & ETH-USD) from the Coinbase WebSocket feed into an embedded **DuckDB** columnar database. An automated pipeline calculates moving average crossovers, rolling volatility, and statistical outlier alerts in real time. The front end is a dark-mode **Streamlit** dashboard featuring interactive Plotly charts, an analytical SQL sandbox with window functions, and direct CSV/Excel data export."*

### 2. "Why choose DuckDB instead of traditional relational databases like MySQL?"
> *"Traditional databases like MySQL are row-oriented (OLTP)—they store complete records together, which is ideal for transactional writes but inefficient for analytics. DuckDB is an in-process columnar database (OLAP). When running aggregations like rolling means or volume percentiles over 50,000 rows, DuckDB only reads the target numeric column from disk, yielding 50x faster analytical queries with zero database server overhead."*

### 3. "How do you detect price anomalies without complex machine learning?"
> *"I implemented a statistical **Z-score and Bollinger Band model** ($\pm 2\sigma$). In a normal distribution, ~95% of data points fall within 2 standard deviations of the moving average. When a trade price breaches $Z > 2.0$ alongside a volume surge ($>2\times$ average), it is statistically flagged as an outlier breach in real time without the latency or unpredictability of black-box ML models."*

### 4. "What advanced SQL did you write in this project?"
> *"I designed an interactive SQL intelligence sandbox on DuckDB showcasing production analytical SQL:*
> - *Window aggregation using `AVG() OVER (ROWS BETWEEN 9 PRECEDING AND CURRENT ROW)` for sliding-window smoothing.*
> - *Trade-over-trade return calculations using `LAG()` within Common Table Expressions (CTEs).*
> - *Partitioned volume ranking using `DENSE_RANK() OVER (PARTITION BY symbol ORDER BY volume DESC)`.*
> - *Time-bucket summarization using `date_trunc('minute', timestamp)`."*

---

## 🧪 Automated Testing

All 6 automated unit tests validate database initialization, market simulation, rolling indicators, alert engine persistence, SQL window functions, and export schema integrity.

```bash
python -m pytest tests/ -v
```

```text
============================= test session starts =============================
tests/test_system.py::test_database_initialization PASSED                [ 16%]
tests/test_system.py::test_market_simulator PASSED                       [ 33%]
tests/test_system.py::test_processor_metrics PASSED                      [ 50%]
tests/test_system.py::test_alerts_engine PASSED                          [ 66%]
tests/test_system.py::test_sql_window_function PASSED                    [ 83%]
tests/test_system.py::test_data_export_integrity PASSED                  [100%]
============================== 6 passed in 2.05s ==============================
```

---

## 🗂️ Project Directory Structure

```text
Stochastix/
├── frontend/
│   ├── app.py                      ← Executive Command Center (Streamlit entry point)
│   └── pages/
│       ├── 1_Market_Dynamics.py    ← Fast/Slow SMA crossover & volume surge analysis
│       ├── 2_Risk_and_Outliers.py  ← Bollinger Bands (±2σ), Z-Score outliers & audit log
│       ├── 3_SQL_Intelligence.py   ← Interactive DuckDB Window Functions & SQL sandbox
│       └── 4_Market_Comparison.py  ← Normalized % return, correlation & CSV/Excel export
├── pipeline/
│   ├── ingest.py                   ← Coinbase WebSocket streaming ingest with auto-reconnect
│   ├── simulator.py                ← Synthetic market tick generator (offline fallback)
│   ├── database.py                 ← Thread-safe DuckDB singleton & schema management
│   ├── processor.py                ← Vectorized SMA, volatility, and Z-score engine
│   └── alerts.py                   ← Risk alert logging and retrieval
├── tests/
│   └── test_system.py              ← 6 automated pytest unit tests
├── .streamlit/
│   └── config.toml                 ← Streamlit dark-mode high-contrast theme configuration
├── Dockerfile                      ← Container build definition
├── docker-compose.yml              ← Multi-service container orchestration
├── requirements.txt                ← Python production dependencies
└── README.md                       ← Complete project documentation & interview guide
```

---

<div align="center">

<!--  ╔══════════════════════════════════════════════════════════╗
      ║              STOCHASTIX  —  HERO FOOTER                 ║
      ╚══════════════════════════════════════════════════════════╝  -->

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:7c3aed,50:9333ea,100:c084fc&height=180&section=footer&text=Built%20with%20%E2%9D%A4%EF%B8%8F%20by%20Stochastix&fontSize=22&fontColor=ffffff&fontAlignY=65&animation=twinkling" width="100%"/>

</div>
