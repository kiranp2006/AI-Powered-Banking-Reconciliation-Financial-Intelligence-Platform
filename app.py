import streamlit as st
from config import DB_PATH
from src.pipeline import run_pipeline
from src.storage import fetch_table
from src.explanations import explain_assessment
st.set_page_config(page_title="RiskSentinel AI",page_icon="🛡️",layout="wide")
st.title("🛡️ RiskSentinel AI")
st.caption("Financial transaction risk monitoring | Synthetic-data portfolio demo")
with st.sidebar:
    st.header("Data ingestion")
    upload=st.file_uploader("Upload transaction CSV",type=["csv"])
    if upload and st.button("Run risk analysis",type="primary"):
        path="data/uploaded_transactions.csv"
        with open(path,"wb") as f: f.write(upload.getbuffer())
        with st.spinner("Validating and scoring transactions..."):
            result=run_pipeline(path,DB_PATH)
        st.success(f"Processed {len(result):,} transactions.")
try:
    k=fetch_table(DB_PATH,"SELECT COUNT(*) total,SUM(CASE WHEN final_score>=60 THEN 1 ELSE 0 END) flagged,SUM(CASE WHEN risk_level='HIGH' THEN 1 ELSE 0 END) high_risk,ROUND(AVG(final_score),2) avg_score FROM risk_assessments").iloc[0]
    if not k.total: st.info("Upload a CSV or generate sample data, then run analysis.")
    else:
        a,b,c,d=st.columns(4)
        a.metric("Assessed",int(k.total)); b.metric("Flagged",int(k.flagged or 0))
        c.metric("High risk",int(k.high_risk or 0)); d.metric("Average score",k.avg_score)
        st.subheader("Risk distribution")
        dist=fetch_table(DB_PATH,"SELECT risk_level,COUNT(*) count FROM risk_assessments GROUP BY risk_level")
        st.bar_chart(dist.set_index("risk_level"))
        st.subheader("Transaction monitoring queue")
        tx=fetch_table(DB_PATH,"SELECT t.transaction_id,t.customer_id,t.event_timestamp,t.amount,t.currency,t.country,r.final_score,r.risk_level,r.triggered_rules FROM transactions t JOIN risk_assessments r USING(transaction_id) ORDER BY r.final_score DESC LIMIT 100")
        st.dataframe(tx,use_container_width=True,hide_index=True)
        st.subheader("AI-assisted investigation")
        if len(tx):
            selected=st.selectbox("Select transaction",tx.transaction_id.tolist())
            if st.button("Generate explanation"):
                row=tx[tx.transaction_id==selected].iloc[0].to_dict()
                st.write(explain_assessment(row,{"final_score":row["final_score"],"risk_level":row["risk_level"],"triggered_rules":row["triggered_rules"]}))
        st.caption("Scores are triage signals. Human investigation is required.")
except Exception as e:
    st.info(f"Database will initialize when you run the pipeline. Details: {e}")
