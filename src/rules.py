import pandas as pd
WEIGHTS = {"HIGH_VALUE":25,"VELOCITY":25,"FOREIGN_COUNTRY":20,
           "MULTIPLE_DEVICES":10,"NIGHT_ACTIVITY":5,"REPEATED_AMOUNT":15,
           "AMOUNT_SPIKE":20}
def apply_rules(x):
    out=[]
    for _,r in x.iterrows():
        flags=[]
        if r.amount >= 10000: flags.append("HIGH_VALUE")
        if r.rolling_1h_count >= 5: flags.append("VELOCITY")
        if r.country_change: flags.append("FOREIGN_COUNTRY")
        if r.device_count >= 3: flags.append("MULTIPLE_DEVICES")
        if r.is_night and r.amount >= 1000: flags.append("NIGHT_ACTIVITY")
        if r.same_amount_count >= 3: flags.append("REPEATED_AMOUNT")
        if r.amount_vs_customer_avg >= 5: flags.append("AMOUNT_SPIKE")
        out.append({"transaction_id":r.transaction_id,
                    "rule_score":min(100,sum(WEIGHTS[f] for f in flags)),
                    "triggered_rules":flags})
    return pd.DataFrame(out)
