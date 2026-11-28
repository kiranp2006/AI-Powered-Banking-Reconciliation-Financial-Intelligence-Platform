import sqlite3
import pandas as pd
from src.schema import initialize_database
def persist_results(data, assessments, db_path):
    initialize_database(db_path)
    with sqlite3.connect(db_path) as c:
        for r in data.itertuples():
            c.execute("INSERT OR IGNORE INTO customers(customer_id,customer_name,customer_segment,home_country) VALUES(?,?,?,?)",
                      (str(r.customer_id),str(r.customer_name),str(r.customer_segment),str(r.home_country)))
            c.execute("""INSERT OR REPLACE INTO transactions
                (transaction_id,customer_id,event_timestamp,amount,currency,merchant_category,channel,country,device_id,source_file)
                VALUES(?,?,?,?,?,?,?,?,?,?)""",
                (str(r.transaction_id),str(r.customer_id),pd.Timestamp(r.event_timestamp).isoformat(),
                 float(r.amount),str(r.currency),str(r.merchant_category),str(r.channel),
                 str(r.country),str(r.device_id),"uploaded_csv"))
        for a in assessments.itertuples():
            c.execute("""INSERT OR REPLACE INTO risk_assessments
                (transaction_id,rule_score,ml_score,final_score,risk_level,triggered_rules,model_version)
                VALUES(?,?,?,?,?,?,?)""",
                (str(a.transaction_id),float(a.rule_score),float(a.ml_score),float(a.final_score),
                 str(a.risk_level),str(a.triggered_rules),str(a.model_version)))
            if float(a.final_score)>=60:
                row=c.execute("SELECT customer_id FROM transactions WHERE transaction_id=?",
                              (str(a.transaction_id),)).fetchone()
                if row:
                    c.execute("INSERT INTO alerts(transaction_id,customer_id,severity,explanation) VALUES(?,?,?,?)",
                              (str(a.transaction_id),row[0],str(a.risk_level),"Pending AI explanation"))
        c.commit()
def fetch_table(db_path, query, params=()):
    initialize_database(db_path)
    with sqlite3.connect(db_path) as c:
        return pd.read_sql_query(query,c,params=params)
