# Current limitations

The numbers, rankings, and flagged categories are deterministic and correct. The remaining flaws are in **prose synthesis** — a known 3B model limitation the human approval gate is designed to catch.

## Prose-logic inversions in recommendations

The 3B model occasionally inverts logic in advisory text — for example, recommending renegotiation for a category with *low* off-contract spend. The numbers and rankings are correct; only the narrative recommendations show this flaw.

## Facilities listed among maverick categories

Facilities at 7.85% off-contract is below the 10% policy threshold, so it is not actually flagged — but the model sometimes includes it in the ranking because `by_category` contains all five categories, not just the flagged ones. Prompt rule 13 explicitly excludes below-threshold categories, but a 3B model is not fully reliable at following negative instructions.

## Savings estimate not always cited

The tool computes a grounded savings estimate (₹7.84 L point, band ₹4.7 L – ₹9.4 L), but the model sometimes writes generic recommendations ("explore opportunities") instead of quoting the exact figures. Prompt rule 12 tells it to quote the numbers, but a small model does not always comply.

## Synthetic data only

The spend CSV is synthetic (240 rows, seeded RNG). The schema maps to public sources like EU TED or USAspending, but the prototype has not been tested against real procurement exports — which would have messier headers, wider category sets, and multi-currency fields.

## TF-IDF, not embeddings

The policy retriever uses lexical matching. Questions with very different wording than the policy text (paraphrases) will miss. The `_retrieve(question, k)` interface is designed to be swapped for Ollama embeddings or a vector store without changing the graph.

## In-memory TF-IDF cache

The policy index is built once and cached at module level — the one piece of global state in the project. It is read-only after build, so nodes stay effectively pure, but the policy file is not re-read if it changes mid-process.

## Approval gate is post-graph, not mid-graph

`approval_node` sets a flag, and the CLI collects the y/n decision after the graph finishes. A production system would use LangGraph's `interrupt()` with a checkpointer to pause mid-graph and resume from the same state. The governance boundary is the same; the implementation is simpler for a 6-hour prototype.

## Scoped to spend analysis

The tools cover supplier concentration, tail spend, price variance, and contract compliance. Full source-to-pay would need additional tools (demand forecasting, supplier risk scoring, contract clause extraction) and a bigger policy corpus.

## Small-model prose quality

The briefs are readable and grounded, but verbose and occasionally generic. A 7B+ model or a paid cloud API would produce tighter prose. The architecture was deliberately built so this swap is a one-line change.