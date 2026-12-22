import sqlite3
import pandas as pd
from common import DB, run_sql, OUT

df = pd.read_csv(DB.parent / "hillstrom.csv")
df.columns = df.columns.str.lower()
df.insert(0, "customer_id", range(1, len(df) + 1))
with sqlite3.connect(DB) as con:
    df.to_sql("customers", con, if_exists="replace", index=False)

for name in ["quality", "kpi_by_arm", "segment_lift"]:
    res = run_sql(f"{name}.sql")
    res.to_csv(OUT / f"{name}.csv", index=False)
    print(f"\n--- {name} ---\n{res.head(12).to_string(index=False)}")
