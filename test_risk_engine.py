import pandas as pd
from src.ingestion import validate_transactions
from src.features import build_features
from src.rules import apply_rules
from src.scoring import combine_scores
def sample():
    return pd.DataFrame([{"transaction_id":"T1","customer_id":"C1","event_timestamp":"2026-01-01T02:00:00Z","amount":15000,"currency":"USD","merchant_category":"ONLINE","channel":"ONLINE","country":"US","home_country":"IN","device_id":"D1"}])
def test_validation_drops_negative_amount():
    d=sample(); d.loc[0,"amount"]=-10
    assert validate_transactions(d).empty
def test_rules_detect_high_value_and_foreign_country():
    f=build_features(validate_transactions(sample())); r=apply_rules(f).iloc[0]
    assert "HIGH_VALUE" in r.triggered_rules and "FOREIGN_COUNTRY" in r.triggered_rules
def test_score_is_bounded():
    rules=pd.DataFrame([{"transaction_id":"T1","rule_score":80,"triggered_rules":["HIGH_VALUE"]}])
    ml=pd.DataFrame([{"transaction_id":"T1","ml_score":90}])
    result=combine_scores(rules,ml).iloc[0]
    assert 0<=result.final_score<=100
    assert result.risk_level in {"LOW","MEDIUM","HIGH"}
