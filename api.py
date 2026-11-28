from fastapi import FastAPI,HTTPException
from config import DB_PATH
from src.storage import fetch_table
app=FastAPI(title="RiskSentinel AI API",version="1.0.0")
@app.get("/health")
def health(): return {"status":"ok","service":"RiskSentinel AI"}
@app.get("/metrics")
def metrics():
    try:
        d=fetch_table(DB_PATH,"SELECT COUNT(*) total,SUM(CASE WHEN final_score>=60 THEN 1 ELSE 0 END) flagged,ROUND(AVG(final_score),2) average_score FROM risk_assessments")
        return d.fillna(0).to_dict(orient="records")[0]
    except Exception as e: raise HTTPException(status_code=500,detail=str(e))
@app.get("/alerts")
def alerts(limit:int=100):
    if not 1<=limit<=1000: raise HTTPException(status_code=400,detail="limit must be 1..1000")
    d=fetch_table(DB_PATH,"SELECT a.alert_id,a.transaction_id,a.customer_id,a.severity,a.alert_status,r.final_score,r.triggered_rules FROM alerts a JOIN risk_assessments r USING(transaction_id) ORDER BY r.final_score DESC LIMIT ?",(limit,))
    return d.to_dict(orient="records")
