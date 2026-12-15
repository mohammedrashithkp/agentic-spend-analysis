from __future__ import annotations
import pandas as pd

CATEGORY_CANON = {
    "IT HARDWARE": "IT Hardware",
    "TRAVEL": "Travel",
    "CONSULTING": "Consulting",
    "FACILITIES": "Facilities",
    "MARKETING": "Marketing",
}

def load_spend(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    
    df.columns = df.columns.str.strip() #strip whitespace from column names
    
    for c in df.select_dtypes(include="object").columns: # in pandas strings default to object dtype
        df[c] = df[c].str.strip() #strip whitesapce from each text columns
    if "category" in df.columns:
        df["category"] = (df["category"].str.upper().map(CATEGORY_CANON).fillna(df["category"]) )
# make every text uppercase 
    # -> look each value up in dictionary 
        # -> if values are found ,replace values with canonical values 
        # ->if not found , keep the original value

    if "contract_flag" in df.columns:
        df["contract_flag"] = df["contract_flag"].astype(bool)
    #convert contract flag into a boolian feature
    
    return df

def spend_by_supplier(df:pd.DataFrame, top_n: int = 5) -> dict:
    totals = (
        df.groupby("supplier")["amount"].sum().sort_values(ascending=False))

    total_spend = float(totals.sum())
    top = totals.head(top_n)
    if total_spend: top3_share = float(totals.head(3).sum() * 100 / total_spend )
    else: top3_share = 0.0
    
    return {
        "total_spend" : round(total_spend,2),
        "supplier_count": int(len(totals)),
        "top_suppliers" : [{"supplier" : str(name),
                            "spend": round(float(val),2),
                            "share_pct": round(float(val) * 100 / total_spend ,2) if total_spend else 0.0 ,}
                          for name,val in top.items() ],
        "top3_concentration_pct": round(top3_share,2),
    }


def tail_spend(df:pd.DataFrame,threshold: float = 100_000.0) -> dict:
    # Tail = suppliers whose total annual spend is below `threshold`.
    # Matches policy: tail spend is spend with suppliers under INR 100,000

    totals= df.groupby("supplier")["amount"].sum()
    tail = totals[ totals < threshold ].sort_values(ascending=True)
    tail_total = float(tail.sum())
    total_spend = float(totals.sum())
    return{
        "threshold": float(threshold),
        "tail_supplier_count":int(len(tail)),
        "tail_spend_total": round(tail_total,2),
        "tail_share_pct": round(tail_total*100 /total_spend,2) if total_spend else 0.0,
        "examples": [{"supplier":str(s),"spend": round(float(v),2)} for s,v in tail.head(10).items()],
    }

def price_variance(df:pd.DataFrame) -> dict:
    # Per category: min/max/mean unit price, spread %, and the suppliers at each extreme.
    # Spread is the business signal — it flags renegotiation and standardization candidates.
    out = {}
    for cat,g in df.groupby("category"):
        min_row = g.loc[g["unit_price"].idxmin()]
        max_row = g.loc[g["unit_price"].idxmax()]
        
        mn = float(g["unit_price"].min())
        mx = float(g["unit_price"].max())
        mean = float(g["unit_price"].mean())

        out[str(cat)] = {
            "min_unit_price": round(mn,2),
            "max_unit_price": round(mx,2),
            "mean_unit_price": round(mean,2),
            "spread_pct": round((mx - mn) *100 / mn,2) if mn else 0.0,
            "min_supplier": str(min_row["supplier"]),
            "max_supplier": str(max_row["supplier"]),

        }
    return out

def contract_compliance(df:pd.DataFrame,threshold_pct: float = 10)-> dict:
    # identify categories with maverick spend above 10% of category spend to trigger a review as per policy
    
    by_cat = df.groupby("category")["amount"].sum() # category, category spend
    off = df[~df["contract_flag"]].groupby("category")["amount"].sum() #off-contract/maverick spend
    result = {}
    flagged = []
    for cat,total in by_cat.items():
        off_amt = float(off.get(cat,0.0))
        pct = off_amt / float(total) * 100 if total else 0.0
        result[str(cat)]={
            "total_spend": round(float(total),2),
            "off_contract_spend": round(off_amt,2),
            "off_contract_pct":round(pct,2),
        }
        if pct > threshold_pct:
            flagged.append(str(cat))

        ranked = sorted(
            (
                {"rank":i+1,
                 "category":cat,
                 "off_contract_pct":data["off_contract_pct"],
                 } for i ,(cat,data) in enumerate(
                     sorted(result.items(),key=lambda kv :kv[1]["off_contract_pct"],reverse=True)
                                                                                                                      )), key=lambda x: x["rank"],)                                                                                                             
    return { "threshold_pct": float(threshold_pct),
            "by_category":result,
            "flagged_categories":flagged,
            "ranked_by_off_contract_pct": ranked,
            }

def estimate_savings(spend: float, rate_pct : float,max_rate_pct:float = 15.0) -> dict:
    # safe savings calculator with an upper limit on rate.
    rate = max(0.0,min(float(rate_pct),float(max_rate_pct)))
    point = float(spend) * rate /100.0
    low = float(spend) * (rate * 0.6)/100
    high = float(spend) * min(rate * 1.2,max_rate_pct)/100.0

    return {
        "spend": round(float(spend),2),
        "rate_pct": round(rate,2),
        "savings_point": round(point,2),
        "savings_low": round(low,2),
        "savings_high": round(high,2),
        "note": "Illustrative estimate only; validate against baseline before reporting.",
    }
