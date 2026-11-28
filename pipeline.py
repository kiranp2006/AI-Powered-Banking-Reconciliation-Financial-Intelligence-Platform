from src.ingestion import load_transactions
from src.features import build_features
from src.rules import apply_rules
from src.ml_model import score_anomalies
from src.scoring import combine_scores
from src.storage import persist_results
from config import DB_PATH
def run_pipeline(csv_path, db_path=DB_PATH):
    data=load_transactions(csv_path)
    features=build_features(data)
    rules=apply_rules(features)
    ml=score_anomalies(features)
    assessments=combine_scores(rules,ml)
    persist_results(data,assessments,db_path)
    return assessments
