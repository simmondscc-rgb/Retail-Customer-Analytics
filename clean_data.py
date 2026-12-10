"""Clean raw data; every fix is counted and written to cleaning_log.md."""
import pandas as pd, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = f"{HERE}/data"
o = pd.read_csv(f"{D}/raw_orders.csv", dtype=str); c = pd.read_csv(f"{D}/raw_customers.csv", dtype=str).fillna("")
log = {"Raw order lines": len(o)}
b = len(o); o = o.drop_duplicates(); log["Exact duplicate rows removed"] = b - len(o)
old = o["category"].copy(); o["category"] = o["category"].str.strip().str.title()
log["Category labels standardised (case/spacing)"] = int((old != o["category"]).sum())
sl = o["order_date"].str.contains("/")
o.loc[sl,"order_date"] = pd.to_datetime(o.loc[sl,"order_date"], format="%d/%m/%Y").dt.strftime("%Y-%m-%d")
log["Dates converted from DD/MM/YYYY to ISO"] = int(sl.sum())
o["quantity"] = pd.to_numeric(o["quantity"]); o["unit_price"] = pd.to_numeric(o["unit_price"], errors="coerce")
bad = o["quantity"] <= 0; log["Invalid quantities removed (<=0)"] = int(bad.sum()); o = o[~bad].copy()
med = o.groupby("product_id")["unit_price"].transform("median")
out = o["unit_price"] > 5*med; log["Price outliers corrected (>5x product median)"] = int(out.sum()); o.loc[out,"unit_price"] = med[out]
ms = o["unit_price"].isna(); log["Missing prices imputed (product median)"] = int(ms.sum()); o.loc[ms,"unit_price"] = med[ms]
o["revenue"] = (o["quantity"]*o["unit_price"]).round(2)
log["Missing cities set to 'Unknown'"] = int((c["city"]=="").sum())
c["city"] = c["city"].str.strip().str.title().replace("", "Unknown")
log["Clean order lines"] = len(o)
o.to_csv(f"{D}/clean_orders.csv", index=False); c.to_csv(f"{D}/clean_customers.csv", index=False)
with open(f"{HERE}/cleaning_log.md","w") as f:
    f.write("| Step | Rows affected |\n|---|---|\n" + "\n".join(f"| {k} | {v} |" for k,v in log.items()) + "\n")
print(open(f"{HERE}/cleaning_log.md").read())
