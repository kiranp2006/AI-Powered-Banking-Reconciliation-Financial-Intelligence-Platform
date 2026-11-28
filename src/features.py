import math
import pandas as pd
def build_features(df):
    x = df.copy()
    x["event_timestamp"] = pd.to_datetime(x.event_timestamp, utc=True)
    x["hour"] = x.event_timestamp.dt.hour
    x["is_night"] = x.hour.between(0,5).astype(int)
    x["amount_log"] = (x.amount.clip(lower=0)+1).map(math.log)
    x["customer_avg_amount"] = x.groupby("customer_id").amount.transform("mean")
    x["amount_vs_customer_avg"] = x.amount / x.customer_avg_amount.replace(0,1)
    x["customer_tx_count"] = x.groupby("customer_id").transaction_id.transform("count")
    x["country_change"] = (x.country.str.upper()!=x.home_country.str.upper()).astype(int)
    x["device_count"] = x.groupby("customer_id").device_id.transform("nunique")
    x["same_amount_count"] = x.groupby(["customer_id","amount"]).transaction_id.transform("count")
    x["rolling_1h_count"] = 0
    for _, idx in x.groupby("customer_id").groups.items():
        part = x.loc[idx].sort_values("event_timestamp")
        secs = (part.event_timestamp.astype("int64")//10**9).tolist()
        left, counts = 0, []
        for right, now in enumerate(secs):
            while now-secs[left] > 3600: left += 1
            counts.append(right-left+1)
        x.loc[part.index,"rolling_1h_count"] = counts
    return x
