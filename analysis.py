"""Load cleaned data into SQLite, run sql/analysis.sql, export one CSV per query."""
import sqlite3, re, os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f"{HERE}/outputs", exist_ok=True)
con = sqlite3.connect(":memory:")
pd.read_csv(f"{HERE}/data/clean_orders.csv").to_sql("orders", con, index=False)
pd.read_csv(f"{HERE}/data/clean_customers.csv").to_sql("customers", con, index=False)
parts = re.split(r"-- name: (\w+)\n", open(f"{HERE}/sql/analysis.sql").read())[1:]
for name, sql in zip(parts[::2], parts[1::2]):
    if name.startswith("setup_"): con.executescript(sql); continue
    df = pd.read_sql(sql, con); df.to_csv(f"{HERE}/outputs/{name}.csv", index=False)
    print(f"\n== {name} ==\n{df.head(12).to_string(index=False)}")
pd.read_sql("SELECT * FROM rfm", con).to_csv(f"{HERE}/outputs/rfm_customers.csv", index=False)
