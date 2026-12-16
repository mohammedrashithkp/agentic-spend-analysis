"""Print embedding similarity scores for the approval-limit question."""
from app.nodes import _embeddings, _build_policy_index, _cosine_scores

QUESTION = "What is the purchase order approval limit?"

chunks, matrix = _build_policy_index()
q_vec = _embeddings.embed_query(QUESTION)
scores = _cosine_scores(q_vec, matrix)

print(f"Question: {QUESTION}\n")
for c, s in sorted(zip(chunks, scores), key=lambda x: -x[1]):
    print(f"{s:.3f}  {c['title']}")