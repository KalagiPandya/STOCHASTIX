import os
import sys
import time
import threading
import duckdb

# Ensure UTF-8 output on Windows consoles if possible
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Default database path in the project root or configurable via env
DEFAULT_DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "stochastix.db"))
DB_PATH = os.getenv("STOCHASTIX_DB_PATH", DEFAULT_DB_PATH)

_DB_LOCK = threading.Lock()
_SHARED_CONNECTION = None

def get_db_connection(read_only=False, max_retries=5):
    """
    Returns a thread-safe cursor from the shared DuckDB connection.
    This prevents Windows OS file locking conflicts across threads and processes.
    """
    global _SHARED_CONNECTION
    
    db_dir = os.path.dirname(DB_PATH)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)

    with _DB_LOCK:
        if _SHARED_CONNECTION is None:
            for attempt in range(max_retries):
                try:
                    # Open shared in-process connection
                    _SHARED_CONNECTION = duckdb.connect(DB_PATH, read_only=False)
                    break
                except duckdb.IOException as e:
                    if attempt < max_retries - 1:
                        time.sleep(0.15)
                    else:
                        # Fallback to read-only attempt if write lock is held externally
                        try:
                            _SHARED_CONNECTION = duckdb.connect(DB_PATH, read_only=True)
                        except Exception:
                            raise e

        # Return a thread-specific cursor that shares the memory cache safely
        try:
            return _SHARED_CONNECTION.cursor()
        except Exception:
            # Reconnect if connection was invalidated
            _SHARED_CONNECTION = duckdb.connect(DB_PATH, read_only=False)
            return _SHARED_CONNECTION.cursor()

def init_db():
    """Initializes the optimized columnar tables for market data, metrics, and alerts."""
    conn = get_db_connection(read_only=False)
    
    conn.execute("""
        CREATE TABLE IF NOT EXISTS market_data (
            timestamp TIMESTAMP,
            symbol VARCHAR,
            price DOUBLE,
            volume DOUBLE
        )
    """)
    
    conn.execute("""
        CREATE TABLE IF NOT EXISTS analytics_metrics (
            timestamp TIMESTAMP,
            symbol VARCHAR,
            sma_14 DOUBLE,
            volatility DOUBLE,
            z_score DOUBLE,
            is_anomaly BOOLEAN
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            timestamp TIMESTAMP,
            symbol VARCHAR,
            alert_type VARCHAR,
            message VARCHAR,
            severity VARCHAR
        )
    """)
    
    # We do not close the shared connection, cursors close automatically
    print(f"[DB] Initialized Stochastix database tables at: {DB_PATH}")

if __name__ == "__main__":
    init_db()