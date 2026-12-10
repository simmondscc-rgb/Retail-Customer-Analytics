"""Generate a deliberately messy synthetic e-commerce dataset (seed 7)."""
pip install pandas
import random, csv, os
from datetime import date, timedelta
rng = random.Random(7)
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f"{HERE}/data", exist_ok=True)
CITIES = ["Delhi","Mumbai","Bengaluru","Chennai","Kolkata","Pune","Hyderabad","Jaipur"]
CATS = {"Electronics":(500,15000),"Fashion":(300,3500),"Home":(200,6000),"Beauty":(150,2500),"Books":(100,900),"Sports":(300,8000)}
products = []
for cat,(lo,hi) in CATS.items():
    for _ in range(6): products.append((f"P{len(products)+1:03d}", cat, round(rng.uniform(lo,hi),2)))
SEGMENTS = [("loyal",0.20,(6,14)),("occasional",0.45,(2,6)),("one_time",0.35,(1,1))]
START, END = date(2025,1,1), date(2025,12,31)
customers, lines, oid = [], [], 1
for i in range(1,2001):
    cid = f"C{i:04d}"; signup = START + timedelta(days=rng.randint(0,272))
    seg,_,(lo,hi) = rng.choices(SEGMENTS, weights=[s[1] for s in SEGMENTS])[0]
    customers.append({"customer_id":cid,"signup_date":signup.isoformat(),"city":rng.choice(CITIES)})
    span = (END-signup).days
    for _ in range(rng.randint(lo,hi)):
        d = signup + timedelta(days=rng.randint(0, min(30,span) if seg=="one_time" else span))
        status = rng.choices(["Delivered","Returned","Cancelled"],[0.85,0.08,0.07])[0]
        for _ in range(rng.choice([1,1,2,3])):
            pid,cat,price = rng.choice(products)
            lines.append({"order_id":f"O{oid:06d}","customer_id":cid,"product_id":pid,"category":cat,
                "quantity":rng.choices([1,2,3],[0.7,0.2,0.1])[0],"unit_price":price,"order_date":d.isoformat(),"status":status})
        oid += 1
n = len(lines)
for r in rng.sample(lines,int(n*0.01)): r["unit_price"] = ""                       # missing prices
for r in rng.sample(lines,int(n*0.05)): r["category"] = rng.choice([r["category"].upper(), r["category"].lower(), f" {r['category']} "])
for r in rng.sample(lines,12):                                                      # price typos (x100)
    if r["unit_price"] != "": r["unit_price"] = round(float(r["unit_price"])*100,2)
for r in rng.sample(lines,int(n*0.03)):                                             # mixed date format
    y,m,d = r["order_date"].split("-"); r["order_date"] = f"{d}/{m}/{y}"
for r in rng.sample(lines,int(n*0.003)): r["quantity"] = rng.choice([0,-1,-2])      # invalid quantity
lines += [dict(r) for r in rng.sample(lines,int(n*0.015))]                          # exact duplicates
rng.shuffle(lines)
for c in rng.sample(customers,int(len(customers)*0.04)): c["city"] = ""
for c in rng.sample(customers,int(len(customers)*0.05)): c["city"] = c["city"].lower()
for name,rows in (("raw_orders",lines),("raw_customers",customers)):
    with open(f"{HERE}/data/{name}.csv","w",newline="") as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(f"raw_orders: {len(lines)} rows | raw_customers: {len(customers)} rows")
