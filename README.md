# RiskSentinel AI
### AI-assisted Financial Risk Monitoring | Python · SQL · Databricks · ML

RiskSentinel AI is an educational portfolio application combining transaction validation, transparent risk rules, Isolation Forest anomaly detection, SQL persistence, optional LLM explanations, Streamlit analytics and a FastAPI service.

> Independent synthetic-data portfolio project. Not an official JPMorgan Chase product, does not use JPMorgan data, and is not validated for production fraud/AML decisions.

## Features
- CSV ingestion, schema validation, null handling and deduplication
- Rules: high value, transaction velocity, country mismatch, multiple devices, night activity, repeated amounts and customer-relative amount spikes
- Unsupervised Isolation Forest anomaly detection
- Weighted risk score: 60% rules + 40% ML
- SQL tables for customers, transactions, assessments, alerts and investigation cases
- Optional LLM investigation summaries; deterministic fallback works without an API key
- Streamlit dashboard, FastAPI endpoints and Databricks Delta medallion notebook

## Architecture
CSV/API → Python validation/features → SQL/Delta Lake → Rules + Isolation Forest → Risk score → AI explanation → Dashboard/API.

## Windows setup
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python -m src.generate_data --rows 1500
python -c "from src.pipeline import run_pipeline; x=run_pipeline('data/sample_transactions.csv'); print(x.head(10).to_string(index=False))"
streamlit run app.py
```

## REST API
Open another terminal:
```powershell
.\.venv\Scripts\Activate.ps1
uvicorn api:app --reload
```
- `GET /health`
- `GET /metrics`
- `GET /alerts?limit=100`
- Swagger UI: http://127.0.0.1:8000/docs

## Optional LLM
Set `OPENAI_API_KEY` and `OPENAI_MODEL` in `.env`. Without a key, a deterministic explanation is used. Never send real customer or regulated data to an external model without approved privacy, security and legal controls.

## Databricks
Upload `databricks/01_bronze_silver_gold.py` as a notebook, place the generated CSV in an approved Unity Catalog Volume, replace catalog/schema/volume placeholders, attach a Spark cluster and run. The notebook builds Bronze, Silver and Gold Delta tables. The local app uses SQLite; production should use an approved managed SQL platform.

## Risk score
`final_score = 0.60 × rule_score + 0.40 × ml_score`
- LOW: below 40
- MEDIUM: 40–74.99
- HIGH: 75 and above
The alert queue threshold is 60. These are demonstration defaults, not calibrated thresholds. The model is trained on the current uploaded batch, so its scores are relative to that batch, not calibrated probabilities.

## Database schema
See `sql/schema.sql` and `src/schema.py`. Tables: customers, transactions, risk_assessments, alerts, investigation_cases.

## Tests
```powershell
pytest -q
```

## Production hardening roadmap
Use managed SQL, encryption, least-privilege access, secret management, data lineage, batch idempotency, model registry, labeled-data validation, drift monitoring, precision/recall and false-positive reporting, role-based case management, audit trails, retention controls and human approval gates. Add streaming ingestion and workflow orchestration for low-latency monitoring.

## Resume bullet
**RiskSentinel AI — Financial Risk Monitoring Platform:** Developed a Python and SQL transaction-monitoring pipeline combining rule-based indicators and Isolation Forest anomaly detection; implemented weighted risk scoring, alert persistence, optional AI investigation summaries, Streamlit analytics, FastAPI endpoints and a Databricks Delta Lake medallion workflow.

## Limitations
Synthetic data only. Country mismatch and unusual amount are weak proxy signals, not proof of wrongdoing. Production use requires representative data, calibrated models, independent validation, privacy controls and trained human investigators.
