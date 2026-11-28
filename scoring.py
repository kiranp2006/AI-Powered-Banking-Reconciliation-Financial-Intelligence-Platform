import pandas as pd
MODEL_VERSION="isolation-forest-v1.0"
def combine_scores(rules, ml):
    x=rules.merge(ml,on="transaction_id",how="left")
    x["ml_score"]=x.ml_score.fillna(0)
    x["final_score"]=(0.60*x.rule_score+0.40*x.ml_score).round(2)
    x["risk_level"]=x.final_score.map(lambda s:"HIGH" if s>=75 else ("MEDIUM" if s>=40 else "LOW"))
    x["triggered_rules"]=x.triggered_rules.map(lambda a:"|".join(a) if isinstance(a,list) else str(a))
    x["model_version"]=MODEL_VERSION
    return x
