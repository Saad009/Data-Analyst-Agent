import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

random.seed(42)
np.random.seed(42)

PRODUCTS = [
    {"name": "Industrieventil A1", "category": "Ventile", "base_price": 245.00},
    {"name": "Industrieventil B2", "category": "Ventile", "base_price": 189.00},
    {"name": "Drucksensor X10", "category": "Sensoren", "base_price": 380.00},
    {"name": "Drucksensor X20", "category": "Sensoren", "base_price": 420.00},
    {"name": "Pumpe P100", "category": "Pumpen", "base_price": 1250.00},
    {"name": "Pumpe P200", "category": "Pumpen", "base_price": 1875.00},
    {"name": "Steuerungsmodul M1", "category": "Steuerung", "base_price": 560.00},
    {"name": "Steuerungsmodul M2", "category": "Steuerung", "base_price": 720.00},
    {"name": "Dichtungsset DS1", "category": "Dichtungen", "base_price": 45.00},
    {"name": "Dichtungsset DS2", "category": "Dichtungen", "base_price": 78.00},
]

REGIONS = ["Bayern", "NRW", "Baden-Wuerttemberg", "Hessen", "Hamburg"]
SALES_REPS = ["Klaus Mueller", "Sarah Schmidt", "Thomas Weber", "Anna Fischer", "Marco Bauer"]

rows = []
start_date = datetime(2024, 1, 1)

for _ in range(500):
    product = random.choice(PRODUCTS)
    region = random.choice(REGIONS)
    rep = random.choice(SALES_REPS)
    date = start_date + timedelta(days=random.randint(0, 364))
    quantity = random.randint(1, 20)
    discount = round(random.uniform(0, 0.25), 2)
    unit_price = round(product["base_price"] * (1 - discount), 2)
    revenue = round(unit_price * quantity, 2)
    cost = round(product["base_price"] * 0.6 * quantity, 2)
    profit = round(revenue - cost, 2)
    margin = round((profit / revenue) * 100, 1) if revenue > 0 else 0

    rows.append({
        "date": date.strftime("%Y-%m-%d"),
        "product": product["name"],
        "category": product["category"],
        "region": region,
        "sales_rep": rep,
        "quantity": quantity,
        "unit_price": unit_price,
        "discount_pct": discount,
        "revenue_eur": revenue,
        "cost_eur": cost,
        "profit_eur": profit,
        "margin_pct": margin,
    })

df = pd.DataFrame(rows)
df = df.sort_values("date").reset_index(drop=True)

os.makedirs("data", exist_ok=True)
df.to_csv("data/sample_sales.csv", index=False)
print(f"Done! {len(df)} rows saved to data/sample_sales.csv")
print(f"Columns: {list(df.columns)}")
print(df.head())
