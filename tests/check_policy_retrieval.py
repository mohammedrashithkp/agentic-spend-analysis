"""Test that embedding retrieval with the min_score floor returns the right section."""
from app.nodes import _retrieve

QUESTIONS = {
    "What is the purchase order approval limit?": "1. Purchase Order Approval Limits",
    "What is our policy on contract compliance?": "4. Contract Compliance",
    "What is the tail spend definition?": "3. Tail Spend",
    "Which suppliers are preferred?": "2. Preferred Suppliers",
    "How should savings be validated?": "5. Savings Validation",
}

for q, expected in QUESTIONS.items():
    hits = _retrieve(q, k=2)
    titles = [h["title"] for h in hits]
    ok = expected in titles
    print(f"{'✓' if ok else '✗'} {q}")
    print(f"    expected: {expected}")
    print(f"    got:      {titles}")