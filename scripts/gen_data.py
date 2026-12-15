import random
import csv 
from pathlib import Path

random.seed(42) #reproducible

CATEGORIES = {
    "IT HARDWARE":{"unit_range":(20000,90000),"suppliers":["TekNova","BitWare","CoreTech"]},
    "Travel":        {"unit_range": (4000, 18000),  "suppliers": ["SkyLink Travel", "GoTrip", "FlyDeal"]},
    "Consulting":    {"unit_range": (50000, 300000),"suppliers": ["Apex Advisory", "BrightPath", "StratEdge"]},
    "Facilities":    {"unit_range": (1500, 12000),  "suppliers": ["CleanCo", "FixItPro", "SafeGuard"]},
    "Marketing":     {"unit_range": (8000, 60000),  "suppliers": ["AdReach", "Brandly", "PixelWorks"]},
}

# Many tiny "tail" suppliers
for i in range(1,13):
    TAIL_SUPPLIERS = [f"LocalVendor{i:02d}" for i in range(1,13)]
SITES = ["Mumbai","Delhi","Bangalore","Kolkata"]

rows = []
invoice_id = 1000

# strategic suppliers : large,sometimes no contract
for _ in range(180):
    category = random.choice(list(CATEGORIES))
    supplier = random.choice(CATEGORIES[category]["suppliers"])
    qty = random.randint(1,20)
    unit_price = random.randint(*CATEGORIES[category]["unit_range"])
    # assuming 15% strategic purchases being off-contract (Maverick spend)
    contract_flag = random.random() > 0.15
    amount = qty * unit_price
    invoice_id += 1
    rows.append({"invoice_id":invoice_id,
                 "supplier":supplier,
                 "category":category,
                 "quantity":qty,
                 "unit_price":unit_price,
                 "amount":amount,
                 "site":random.choice(SITES),
                 "contract_flag":contract_flag,
                 })

# Tail spend: many small suppliers, low amounts

for _ in range(60):
    supplier = random.choice(TAIL_SUPPLIERS)
    category = "Facilities" if random.random() < 0.6 else "IT Hardware"
    qty = random.randint(1,3)
    unit_price = random.randint(800,3000)
    invoice_id += 1
    rows.append({        
        "invoice_id": invoice_id,
        "supplier": supplier,
        "category": category,
        "quantity": qty,
        "unit_price": unit_price,
        "amount": qty * unit_price,
        "site": random.choice(SITES),
        "contract_flag": False,  # tail spend is typically off-contract

    }) 

out = Path(__file__).resolve().parent.parent / "data" /"spend.csv"
out.parent.mkdir(exist_ok=True)
with out.open("w",newline="",encoding="utf-8") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
print(f"Wrote {len(rows)} rows to {out}")




