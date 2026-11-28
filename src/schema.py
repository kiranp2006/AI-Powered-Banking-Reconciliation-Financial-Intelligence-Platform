import sqlite3
from pathlib import Path

SCHEMA = '''
CREATE TABLE IF NOT EXISTS customers (
 customer_id TEXT PRIMARY KEY, customer_name TEXT, customer_segment TEXT,
 home_country TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS transactions (
 transaction_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL,
 event_timestamp TEXT NOT NULL, amount REAL NOT NULL CHECK(amount >= 0),
 currency TEXT NOT NULL, merchant_category TEXT, channel TEXT, country TEXT,
 device_id TEXT, status TEXT DEFAULT 'SETTLED', source_file TEXT,
 ingested_at TEXT DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);
CREATE TABLE IF NOT EXISTS risk_assessments (
 assessment_id INTEGER PRIMARY KEY AUTOINCREMENT,
 transaction_id TEXT NOT NULL UNIQUE, rule_score REAL NOT NULL,
 ml_score REAL NOT NULL, final_score REAL NOT NULL, risk_level TEXT NOT NULL,
 triggered_rules TEXT NOT NULL, model_version TEXT NOT NULL,
 assessed_at TEXT DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(transaction_id) REFERENCES transactions(transaction_id)
);
CREATE TABLE IF NOT EXISTS alerts (
 alert_id INTEGER PRIMARY KEY AUTOINCREMENT, transaction_id TEXT NOT NULL,
 customer_id TEXT NOT NULL, severity TEXT NOT NULL,
 alert_status TEXT NOT NULL DEFAULT 'OPEN', explanation TEXT,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(transaction_id) REFERENCES transactions(transaction_id)
);
CREATE TABLE IF NOT EXISTS investigation_cases (
 case_id INTEGER PRIMARY KEY AUTOINCREMENT, alert_id INTEGER NOT NULL,
 assigned_to TEXT, case_status TEXT NOT NULL DEFAULT 'NEW',
 analyst_notes TEXT, resolution TEXT, updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(alert_id) REFERENCES alerts(alert_id)
);
CREATE INDEX IF NOT EXISTS idx_tx_customer_time ON transactions(customer_id,event_timestamp);
CREATE INDEX IF NOT EXISTS idx_risk_score ON risk_assessments(final_score DESC);
CREATE INDEX IF NOT EXISTS idx_alert_status ON alerts(alert_status,severity);
'''
def initialize_database(db_path):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.executescript(SCHEMA)
