import argparse
import numpy as np
import pandas as pd
from datetime import datetime,timedelta,timezone
from pathlib import Path
def generate(output="data/sample_transactions.csv",n=1500,seed=42):
    rng=np.random.default_rng(seed); customers=[f"C{i:04d}" for i in range(1,101)]
    now=datetime.now(timezone.utc); rows=[]
    for i in range(n):
        cust=rng.choice(customers); amount=float(round(rng.lognormal(6,.8),2))
        country=rng.choice(["IN","US","GB","SG","AE"],p=[.88,.04,.03,.03,.02])
        if i%97==0: amount=float(rng.integers(12000,30000)); country="US"
        ts=now-timedelta(minutes=int(rng.integers(0,43200)))
        rows.append({"transaction_id":f"T{i+1:07d}","customer_id":cust,
          "event_timestamp":ts.isoformat(),"amount":amount,"currency":"USD",
          "merchant_category":rng.choice(["GROCERY","TRAVEL","RETAIL","FUEL","ONLINE"]),
          "channel":rng.choice(["CARD","ONLINE","TRANSFER"]),"country":country,
          "home_country":"IN","device_id":f"D{int(rng.integers(1,180)):04d}",
          "customer_name":f"Customer {cust}","customer_segment":rng.choice(["RETAIL","PREMIUM","SME"])})
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).to_csv(output,index=False)
    print(f"Generated {n} synthetic transactions at {output}")
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--output",default="data/sample_transactions.csv")
    p.add_argument("--rows",type=int,default=1500); a=p.parse_args(); generate(a.output,a.rows)
