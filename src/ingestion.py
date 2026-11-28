import pandas as pd
REQUIRED = {"transaction_id","customer_id","event_timestamp","amount","currency",
            "merchant_category","channel","country","device_id"}
def validate_transactions(df):
    x = df.copy()
    missing = REQUIRED - set(x.columns)
    if missing: raise ValueError(f"Missing required columns: {sorted(missing)}")
    x["event_timestamp"] = pd.to_datetime(x["event_timestamp"], utc=True, errors="coerce")
    x["amount"] = pd.to_numeric(x["amount"], errors="coerce")
    x = x.dropna(subset=["transaction_id","customer_id","event_timestamp","amount","currency"])
    x = x[x.amount >= 0].drop_duplicates("transaction_id", keep="last")
    for c in ["merchant_category","channel","country","device_id"]:
        x[c] = x[c].fillna("UNKNOWN").astype(str)
    if "customer_name" not in x: x["customer_name"] = x["customer_id"]
    if "customer_segment" not in x: x["customer_segment"] = "STANDARD"
    if "home_country" not in x: x["home_country"] = x["country"]
    return x.sort_values("event_timestamp").reset_index(drop=True)
def load_transactions(path):
    return validate_transactions(pd.read_csv(path))
