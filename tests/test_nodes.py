from app.nodes import planner_node, analytics_node, policy_node

questions = [
    "Show the top 5 suppliers by spend",
    "What is the purchase order approval limit?",
    "Are there any categories with maverick spend?",
    "Which suppliers are in tail spend?",
    "What is our policy on contract compliance?",
]

for q in questions:
    route = planner_node({"question": q})["route"]
    print(f"[{route:9}] {q}")

print("\n--- analytics_node ---")
res = analytics_node({"question": "Show the top suppliers"})
ar = res["analytics_results"]
print("keys:", list(ar.keys()))
print("top3 concentration:", ar["spend_by_supplier"]["top3_concentration_pct"])
print("tail suppliers:", ar["tail_spend"]["tail_supplier_count"])
print("savings hint:", ar["savings_estimate"])

print("\n--- policy_node ---")
pol = policy_node({"question": "What is the purchase order approval limit?"})
for c in pol["policy_context"]:
    print("-", c["title"])