import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
COLS=["amount_log","amount_vs_customer_avg","rolling_1h_count",
      "country_change","device_count","is_night","same_amount_count"]
def score_anomalies(x, contamination=0.03):
    if len(x)<5:
        return pd.DataFrame({"transaction_id":x.transaction_id,"ml_score":np.zeros(len(x))})
    matrix=x[COLS].replace([np.inf,-np.inf],np.nan).fillna(0)
    scaled=StandardScaler().fit_transform(matrix)
    model=IsolationForest(n_estimators=200,contamination=contamination,random_state=42)
    model.fit(scaled)
    raw=-model.decision_function(scaled)
    lo,hi=float(raw.min()),float(raw.max())
    scores=np.zeros(len(raw)) if hi==lo else 100*(raw-lo)/(hi-lo)
    return pd.DataFrame({"transaction_id":x.transaction_id,"ml_score":scores})
