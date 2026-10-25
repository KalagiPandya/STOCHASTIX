import os
import sys
import pytest
import pandas as pd

# Ensure test DB is isolated from live running application to avoid Windows file-locking collisions
TEST_DB = os.path.abspath(os.path.join(os.path.dirname(__file__), "test_stochastix.db"))
os.environ["STOCHASTIX_DB_PATH"] = TEST_DB

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.database import get_db_connection, init_db
from pipeline.simulator import MarketSimulator
from pipeline.processor import compute_rolling_metrics, save_latest_metrics
from app.alerts import trigger_alert, get_recent_alerts

def test_database_initialization():
    """Validates that DuckDB initializes required tables."""
    init_db()
    conn = get_db_connection(read_only=True)
    tables = [t[0] for t in conn.execute("SHOW TABLES").fetchall()]
    conn.close()
    assert "market_data" in tables
    assert "analytics_metrics" in tables
    assert "alerts" in tables

def test_market_simulator():
    """Validates synthetic stochastic market tick generation."""
    sim = MarketSimulator()
    tick_btc = sim.generate_tick("BTC-USD")
    tick_eth = sim.generate_tick("ETH-USD")
    
    assert tick_btc["symbol"] == "BTC-USD"
    assert tick_btc["price"] > 0
    assert tick_btc["volume"] > 0
    assert tick_eth["symbol"] == "ETH-USD"
    assert tick_eth["price"] > 0

def test_processor_metrics():
    """Validates moving averages, volatility, and z-score indicator calculations."""
    sim = MarketSimulator()
    conn = get_db_connection(read_only=False)
    for _ in range(15):
        t = sim.generate_tick("BTC-USD")
        conn.execute("INSERT INTO market_data (timestamp, symbol, price, volume) VALUES (?, ?, ?, ?)",
                     (t["timestamp"], t["symbol"], t["price"], t["volume"]))
    conn.close()
    
    df = compute_rolling_metrics("BTC-USD", window=10)
    assert df is not None
    assert not df.empty
    assert "sma_14" in df.columns
    assert "volatility" in df.columns
    assert "z_score" in df.columns
    assert "bb_upper" in df.columns
    assert "bb_lower" in df.columns

def test_alerts_engine():
    """Validates that risk alerts are persisted and queryable."""
    res = trigger_alert("BTC-USD", "TEST_ALERT", "Unit test alert message", "INFO")
    assert res is True
    
    df_alerts = get_recent_alerts(limit=5)
    assert not df_alerts.empty

def test_sql_window_function():
    """Validates advanced analytical SQL window function execution on DuckDB."""
    init_db()
    conn = get_db_connection(read_only=True)
    query = """
        SELECT 
            timestamp, symbol, price, 
            AVG(price) OVER (
                PARTITION BY symbol 
                ORDER BY timestamp 
                ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
            ) AS rolling_5_avg 
        FROM market_data 
        LIMIT 10;
    """
    df = conn.execute(query).df()
    conn.close()
    assert "rolling_5_avg" in df.columns

def test_data_export_integrity():
    """Validates dimensional schema integrity for CSV and Power BI reporting."""
    init_db()
    conn = get_db_connection(read_only=True)
    query = """
        SELECT m.timestamp, m.symbol, m.price, m.volume, a.sma_14, a.is_anomaly
        FROM market_data m
        LEFT JOIN analytics_metrics a 
            ON m.timestamp = a.timestamp AND m.symbol = a.symbol
        LIMIT 5;
    """
    df = conn.execute(query).df()
    conn.close()
    assert "price" in df.columns
    assert "volume" in df.columns
