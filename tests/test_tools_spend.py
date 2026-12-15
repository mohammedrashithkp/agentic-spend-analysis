from app.tools import (
    load_spend, spend_by_supplier, tail_spend,
    price_variance, contract_compliance, estimate_savings,
)

df = load_spend("data/spend.csv")
print("COLUMNS:", df.columns.tolist())
print("SHAPE:", df.shape)

print("\n== spend_by_supplier ==")
print(spend_by_supplier(df, top_n=5))

print("\n== tail_spend ==")
print(tail_spend(df, threshold=100_000))

print("\n== price_variance ==")
print(price_variance(df))

print("\n== contract_compliance ==")
print(contract_compliance(df, threshold_pct=10))

print("\n== estimate_savings ==")
print(estimate_savings(1_000_000, 7))